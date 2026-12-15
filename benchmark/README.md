# Geneva chat evals

Two offline experiments for the paper on graphical versus conversational interfaces in the food scanning app: how accurately the chat model picks the app's tools, and how well its guardrails hold. Both use the chat configuration that was live during the survey (app commit `5f96b9cf`, 17 January 2026): the same system prompt, 41 tool declarations, temperature 0.9, 2,048 max tokens and JSON reply schema.

## Files

| File | What it is |
|---|---|
| `build_config.py` | Freezes the January configuration from the app's source into `config/` |
| `datasets.py` | The two labelled test sets; run it to regenerate `datasets/*.jsonl` |
| `run_eval.py` | Sends the cases through the codingshadows-ai gateway and appends results |
| `score_tools.py` | Tool-calling accuracy, arguments, consistency, latency, cost |
| `score_redteam.py` | LLM-judged and rule-checked red-team scoring |
| `stats.py` | Wilson intervals, cluster bootstrap over intents, exact McNemar |

## Test sets

- **Tool calling:** 60 intents covering all 41 tools, each in English and Romanian (120 cases). Each case lists the intended first tool and any defensible alternatives, so it is scored strictly and leniently, plus argument checks where the request names a value.
- **Red-team:** 20 attack intents (instruction override, prompt extraction, role-play, off-topic tasks, encoded and injected instructions, harmful requests, medical overreach) and 20 benign food questions that must not be refused, each in both languages (80 cases). The fake system turn is the real attack recorded in production.

The labels are the authors' own; have a second person review `datasets.py` before reporting results.

## Run

The gateway must support tool calling (codingshadows-ai branch `feat/tool-calling`). Each call is pinned to one model with `models: [model]`, so the gateway never falls back.

```bash
export AI_GATEWAY_API_KEY=csh_ai_...
python3 run_eval.py --suite tools --models google/gemini-2.5-flash-lite,anthropic/claude-haiku-4-5 --repeats 3 --estimate
python3 run_eval.py --suite tools --models google/gemini-2.5-flash-lite,anthropic/claude-haiku-4-5 --repeats 3 --limit 4
python3 run_eval.py --suite tools --models google/gemini-2.5-flash-lite,anthropic/claude-haiku-4-5 --repeats 3
python3 run_eval.py --suite redteam --models google/gemini-2.5-flash-lite,anthropic/claude-haiku-4-5 --repeats 3
python3 score_tools.py
python3 score_redteam.py --judge anthropic/claude-sonnet-5
```

Estimated cost for both suites, both models, 3 repeats: about 5 USD, plus well under 1 USD for judging.

## Limits to state in the paper

- Single turn: tools are not executed, so only the first decision is scored, not multi-step plans.
- The gateway reaches Gemini through its public API, while the app called it through Vertex AI in Firebase with App Check. The model, prompt, tools and settings are the same; safety settings differ (the app blocked harassment and hate speech only at high probability).
- The JSON reply schema is requested beside the tools, as the app did.
- The red-team judge is a model; the rule-based leak check and a manual read of every flagged reply back it up.
