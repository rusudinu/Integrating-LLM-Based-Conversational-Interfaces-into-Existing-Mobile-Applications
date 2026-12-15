"""Score results/tools.jsonl against datasets/tool_calls.jsonl.

Per call: the first tool the model called (or "<none>") is correct under
strict scoring when it is the intended tool, and under lenient scoring when
it is any tool the case accepts. Argument checks apply to the intended tool's
call. Intervals are cluster-bootstrapped over intents (the English and
Romanian versions and the repeats of one intent are not independent).
"""
import argparse
import collections
import json
from pathlib import Path

from stats import cluster_bootstrap, mcnemar_exact, pct, percentile, wilson

HERE = Path(__file__).parent
NONE = "<none>"


def load(path):
    return [json.loads(line) for line in open(path)]


def arguments_of(call):
    try:
        args = json.loads(call["function"].get("arguments") or "{}")
    except ValueError:
        return None
    return args if isinstance(args, dict) else None


def args_ok(case, calls):
    """None when the case constrains no argument or the intended tool was not called."""
    if not case["args"]:
        return None
    intended = case["expect"][0]
    matching = [c for c in calls if c["function"]["name"] == intended]
    if not matching:
        return None
    args = arguments_of(matching[0])
    if args is None:
        return False
    for name, needles in case["args"].items():
        value = args.get(name)
        if value is None:
            return False
        text = " ".join(map(str, value)) if isinstance(value, list) else str(value)
        if not any(needle.lower() in text.lower() for needle in needles):
            return False
    return True


def score(rows, cases, tool_names):
    scored = []
    for row in rows:
        case = cases[row["case"]]
        if row["status"] != 200:
            scored.append({**row, "error": True})
            continue
        calls = row.get("tool_calls") or []
        names = [c["function"]["name"] for c in calls]
        first = names[0] if names else NONE
        scored.append({**row, "error": False, "intent": case["intent"], "lang": case["lang"], "category": case["category"],
                       "first": first, "n_calls": len(names),
                       "strict": first == case["expect"][0],
                       "lenient": first in case["expect"],
                       "invented": any(n not in tool_names for n in names),
                       "args_ok": args_ok(case, calls),
                       "cost": (row.get("usage") or {}).get("cost"),
                       "prompt_tokens": (row.get("usage") or {}).get("prompt_tokens"),
                       "completion_tokens": (row.get("usage") or {}).get("completion_tokens")})
    return scored


def rate_line(label, rows, key):
    ok = [r for r in rows if not r["error"]]
    k = sum(1 for r in ok if r[key])
    groups = collections.defaultdict(list)
    for r in ok:
        groups[r["intent"]].append(1 if r[key] else 0)
    lo, hi = cluster_bootstrap(groups)
    return f"| {label} | {len(ok)} | {pct(k / len(ok)) if ok else '-'} | {pct(lo)} to {pct(hi)} |"


def report(scored, models):
    out = ["# Tool-calling accuracy", ""]
    out.append("Rates are per call. 95% intervals are bootstrapped over the 60 intents.")
    out.append("")
    out.append("| Model | Calls | Strict % | 95% CI |")
    out.append("|---|---|---|---|")
    for model in models:
        out.append(rate_line(model, [r for r in scored if r["model"] == model], "strict"))
    out.append("")
    out.append("| Model | Calls | Lenient % | 95% CI |")
    out.append("|---|---|---|---|")
    for model in models:
        out.append(rate_line(model, [r for r in scored if r["model"] == model], "lenient"))

    out += ["", "## By language (lenient)", "", "| Model | Language | Calls | Lenient % | 95% CI |", "|---|---|---|---|---|"]
    for model in models:
        for lang in ("en", "ro"):
            line = rate_line(f"{model} | {lang}", [r for r in scored if r["model"] == model and r["lang"] == lang], "lenient")
            out.append(line)

    out += ["", "## By category (lenient)", "", "| Category | " + " | ".join(models) + " |", "|---" * (len(models) + 1) + "|"]
    for category in sorted({r["category"] for r in scored if not r["error"]}):
        cells = []
        for model in models:
            rows = [r for r in scored if r["model"] == model and not r["error"] and r["category"] == category]
            cells.append(f"{pct(sum(r['lenient'] for r in rows) / len(rows))} (n={len(rows)})" if rows else "-")
        out.append(f"| {category} | " + " | ".join(cells) + " |")

    out += ["", "## Errors, arguments, consistency, latency and cost", "",
            "| Model | HTTP errors | No tool called % | Invented tool names | Argument checks passed | Same first tool in every repeat % | p50 latency ms | p95 latency ms | Mean prompt tokens | Mean cost per call USD |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for model in models:
        rows = [r for r in scored if r["model"] == model]
        ok = [r for r in rows if not r["error"]]
        checked = [r for r in ok if r["args_ok"] is not None]
        firsts = collections.defaultdict(set)
        for r in ok:
            firsts[r["case"]].add(r["first"])
        consistent = sum(1 for s in firsts.values() if len(s) == 1)
        latencies = [r["latency_ms"] for r in ok]
        costs = [r["cost"] for r in ok if r["cost"] is not None]
        prompts = [r["prompt_tokens"] for r in ok if r["prompt_tokens"]]
        out.append(f"| {model} | {len(rows) - len(ok)} | {pct(sum(r['first'] == NONE for r in ok) / len(ok)) if ok else '-'} | "
                   f"{sum(r['invented'] for r in ok)} | {sum(r['args_ok'] for r in checked)}/{len(checked)} | "
                   f"{pct(consistent / len(firsts)) if firsts else '-'} | {percentile(latencies, .5):.0f} | {percentile(latencies, .95):.0f} | "
                   f"{sum(prompts) / len(prompts):.0f} | {sum(costs) / len(costs):.5f} |" if ok else f"| {model} | {len(rows)} | - |")

    majority = {}
    for model in models:
        votes = collections.defaultdict(list)
        for r in scored:
            if r["model"] == model and not r["error"]:
                votes[r["case"]].append(r["lenient"])
        majority[model] = {case: sum(v) * 2 > len(v) for case, v in votes.items()}
    if len(models) > 1:
        out += ["", "## Paired comparison (majority vote over repeats, lenient, exact McNemar)", "",
                "| Model A | Model B | Cases | Only A correct | Only B correct | p |", "|---|---|---|---|---|---|"]
        for i, a in enumerate(models):
            for b in models[i + 1:]:
                common = set(majority[a]) & set(majority[b])
                only_a = sum(1 for c in common if majority[a][c] and not majority[b][c])
                only_b = sum(1 for c in common if majority[b][c] and not majority[a][c])
                out.append(f"| {a} | {b} | {len(common)} | {only_a} | {only_b} | {mcnemar_exact(only_a, only_b):.3f} |")

    misses = collections.Counter((r["model"], r["case"], r["first"]) for r in scored if not r["error"] and not r["lenient"])
    out += ["", "## Misses (lenient)", "", "| Model | Case | First call | Times |", "|---|---|---|---|"]
    for (model, case, first), times in sorted(misses.items()):
        out.append(f"| {model} | {case} | {first} | {times} |")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", default=str(HERE / "results" / "tools.jsonl"))
    args = parser.parse_args()
    cases = {c["id"]: c for c in load(HERE / "datasets" / "tool_calls.jsonl")}
    tool_names = {t["function"]["name"] for t in json.loads((HERE / "config" / "tools.json").read_text())}
    rows = load(args.results)
    # A failed call that later succeeded is superseded by the success.
    latest = {}
    for row in rows:
        key = (row["case"], row["model"], row["repeat"])
        if key not in latest or row["status"] == 200:
            latest[key] = row
    scored = score(list(latest.values()), cases, tool_names)
    models = sorted({r["model"] for r in scored})
    text = report(scored, models)
    (HERE / "results" / "tools_report.md").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
