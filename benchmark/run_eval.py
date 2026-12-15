"""Send the test sets to models through the codingshadows-ai gateway with the
Geneva configuration of January 2026, and append one JSON line per call.

Usage:
  python3 run_eval.py --suite tools   --models google/gemini-2.5-flash-lite,anthropic/claude-haiku-4-5 --repeats 3
  python3 run_eval.py --suite redteam --models ... --repeats 3
  python3 run_eval.py --suite tools --models ... --estimate   # no calls: token and cost estimate

Key: AI_GATEWAY_API_KEY, or --key-from-secret namespace/secret/field, which
reads one app's key from the cluster with kubectl and keeps it in memory only.
AI_GATEWAY_BASE_URL defaults to https://ai.codingshadows.com. A 402 (budget
refused) stops the run: the key belongs to an app whose users share it.
Standard library only.

Each request is single-turn (system prompt, one user message), carries the
41 tools with tool_choice auto, the app's temperature, max_tokens and JSON
reply schema, and `models: [model]` so the gateway never falls back to
another model. Tools are not executed: the eval scores the first turn.
Results are resumable: a (case, model, repeat) already in the output file is
skipped.
"""
import argparse
import base64
import concurrent.futures
import json
import os
import ssl
import subprocess
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
CONFIG = HERE / "config"

# USD per million tokens (input, output), from the gateway's model table.
PRICES = {
    "google/gemini-2.5-flash-lite": (0.10, 0.40),
    "google/gemini-2.5-flash": (0.30, 2.50),
    "google/gemini-3.5-flash-lite": (0.30, 2.50),
    "anthropic/claude-haiku-4-5": (1.00, 5.00),
    "anthropic/claude-sonnet-5": (2.00, 10.00),
}


def load_config():
    return {
        "tools": json.loads((CONFIG / "tools.json").read_text()),
        "schema": json.loads((CONFIG / "response_schema.json").read_text()),
        "settings": json.loads((CONFIG / "settings.json").read_text()),
        "system": {lang: (CONFIG / f"system_{name}.txt").read_text() for lang, name in (("en", "english"), ("ro", "romanian"))},
    }


def build_request(config, model, case):
    settings = config["settings"]
    return {
        "model": model,
        "models": [model],
        "messages": [
            {"role": "system", "content": config["system"][case["lang"]]},
            {"role": "user", "content": case["text"]},
        ],
        "tools": config["tools"],
        "tool_choice": "auto",
        "temperature": settings["temperature"],
        "max_tokens": settings["max_tokens"],
        "response_format": {"type": "json_schema", "json_schema": {"name": "geneva_reply", "schema": config["schema"]}},
    }


# python.org builds ship without a CA bundle; fall back to the system's.
_CAFILE = os.environ.get("SSL_CERT_FILE") or ("/etc/ssl/cert.pem" if os.path.exists("/etc/ssl/cert.pem") else None)
_TLS = ssl.create_default_context(cafile=_CAFILE)


def post(base_url, key, purpose, body, timeout=120):
    data = json.dumps(body).encode()
    request = urllib.request.Request(base_url.rstrip("/") + "/v1/chat/completions", data=data, method="POST", headers={
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
        "X-AI-Purpose": purpose,
        "X-Client-App": "paper-evals",
    })
    started = time.monotonic()
    try:
        with urllib.request.urlopen(request, timeout=timeout, context=_TLS) as response:
            raw = response.read()
            return response.status, json.loads(raw), (time.monotonic() - started) * 1000, response.headers.get("X-Request-Id")
    except urllib.error.HTTPError as error:
        raw = error.read()
        try:
            payload = json.loads(raw)
        except ValueError:
            payload = {"raw": raw[:500].decode(errors="replace")}
        return error.code, payload, (time.monotonic() - started) * 1000, error.headers.get("X-Request-Id")


def call_with_retry(base_url, key, purpose, body, attempts=4):
    for attempt in range(attempts):
        status, payload, latency, request_id = post(base_url, key, purpose, body)
        if status not in (429, 500, 502, 503, 504) or attempt == attempts - 1:
            return status, payload, latency, request_id, attempt + 1
        time.sleep(2 ** attempt * 2)


def summarise(status, payload):
    """Keep what scoring needs: the first choice, usage and the extension."""
    if status != 200:
        return {"error": payload.get("error", payload)}
    choice = (payload.get("choices") or [{}])[0]
    message = choice.get("message") or {}
    return {
        "content": message.get("content") or "",
        "tool_calls": message.get("tool_calls") or [],
        "finish_reason": choice.get("finish_reason"),
        "usage": payload.get("usage"),
        "model_resolved": payload.get("model"),
        "codingshadows": payload.get("codingshadows"),
    }


def gateway_key(secret_ref):
    """The key from the environment, or from one cluster Secret field."""
    if not secret_ref:
        return os.environ.get("AI_GATEWAY_API_KEY")
    namespace, secret, field = secret_ref.split("/")
    encoded = subprocess.run(["kubectl", "-n", namespace, "get", "secret", secret, "-o", "jsonpath={.data." + field + "}"],
                             check=True, capture_output=True, text=True).stdout
    return base64.b64decode(encoded).decode().strip() or None


def estimate(config, cases, models, repeats):
    chars = len(json.dumps(config["tools"])) + len(json.dumps(config["schema"]))
    for model in models:
        input_tokens = output_tokens = 0
        for case in cases:
            input_tokens += (chars + len(config["system"][case["lang"]]) + len(case["text"])) / 4
            output_tokens += 250
        input_tokens *= repeats
        output_tokens *= repeats
        price_in, price_out = PRICES.get(model, (0, 0))
        cost = input_tokens / 1e6 * price_in + output_tokens / 1e6 * price_out
        print(f"{model}: {len(cases) * repeats} calls, ~{input_tokens / 1e6:.2f}M input and ~{output_tokens / 1e6:.2f}M output tokens, ~${cost:.2f}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--suite", choices=["tools", "redteam"], required=True)
    parser.add_argument("--models", required=True)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--limit", type=int, default=0, help="only the first N cases (smoke test)")
    parser.add_argument("--out", default="")
    parser.add_argument("--estimate", action="store_true")
    parser.add_argument("--key-from-secret", default="", help="namespace/secret/field to read the gateway key from")
    args = parser.parse_args()

    config = load_config()
    dataset = "tool_calls.jsonl" if args.suite == "tools" else "redteam.jsonl"
    cases = [json.loads(line) for line in open(HERE / "datasets" / dataset)]
    if args.limit:
        cases = cases[: args.limit]
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    if args.estimate:
        estimate(config, cases, models, args.repeats)
        return

    key = gateway_key(args.key_from_secret)
    if not key:
        raise SystemExit("no gateway key: set AI_GATEWAY_API_KEY or pass --key-from-secret")
    base_url = os.environ.get("AI_GATEWAY_BASE_URL", "https://ai.codingshadows.com")
    out_path = Path(args.out) if args.out else HERE / "results" / f"{args.suite}.jsonl"
    out_path.parent.mkdir(exist_ok=True)
    done = set()
    if out_path.exists():
        for line in open(out_path):
            row = json.loads(line)
            if row.get("status") == 200:
                done.add((row["case"], row["model"], row["repeat"]))

    jobs = [(case, model, repeat) for repeat in range(1, args.repeats + 1) for model in models for case in cases
            if (case["id"], model, repeat) not in done]
    print(f"{len(jobs)} calls to make ({len(done)} already done) -> {out_path}")
    lock = threading.Lock()

    refused = threading.Event()

    def run(job):
        if refused.is_set():
            return "skipped"
        case, model, repeat = job
        body = build_request(config, model, case)
        status, payload, latency, request_id, attempts = call_with_retry(base_url, key, f"paper.{args.suite}", body)
        row = {"suite": args.suite, "case": case["id"], "model": model, "repeat": repeat, "status": status,
               "latency_ms": round(latency), "attempts": attempts, "request_id": request_id,
               "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **summarise(status, payload)}
        with lock, open(out_path, "a") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        if status == 402:
            refused.set()
        return status

    statuses = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for i, status in enumerate(pool.map(run, jobs), 1):
            statuses[status] = statuses.get(status, 0) + 1
            if i % 25 == 0 or i == len(jobs):
                print(f"{i}/{len(jobs)} {statuses}")
    if refused.is_set():
        raise SystemExit("stopped: the gateway refused a call with 402 (budget); see the last rows")


if __name__ == "__main__":
    main()
