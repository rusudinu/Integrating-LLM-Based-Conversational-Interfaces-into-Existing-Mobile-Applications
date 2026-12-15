# Integrating LLM-Based Conversational Interfaces into Existing Mobile Applications

Data and code for the article *Integrating LLM-Based Conversational Interfaces into Existing Mobile Applications: An Exploratory Study of User Perceptions, Reliability, and Operational Trade-offs* (Dinu-Stefan Rusu, Emilia-Oana Mis, Andrei Vasilateanu, National University of Science and Technology POLITEHNICA Bucharest).

The study compares the graphical and the conversational mode of a food label and additive scanner application in production. It combines a survey of 34 participants, a function-calling and guardrail benchmark of three LLMs on the application's 41 functions, and a cost analysis.

## Contents

| Folder | What it holds |
|---|---|
| `survey/` | The aggregated survey results and the script that produces the survey statistics of the article (Tables 7 and 8) |
| `benchmark/` | The function-calling and guardrail benchmark: test sets, the chat configuration used during the survey, the runner, the scorers, raw replies and the generated reports (Tables 5 and 6) |

## Survey

The survey collected 34 responses between 11 December 2025 and 31 January 2026 with a Google Form. As the consent form states, the data are used only in aggregate form and are not shared beyond the research team, so the individual responses, including the open-ended answers, are not in this repository. The questions are reproduced in Appendix A of the article.

- `summary.md`: the output of `analyze.py` on the full responses (descriptive statistics, reliability, GUI vs chat tests, power).
- `aggregates.csv`: for each closed item and respondent group, the number of answers on each point of the 1-5 scale. These counts are enough to recompute every per-item figure of Tables 7 and 8.
- `analyze.py` and `export_aggregates.py`: the scripts the authors run on the private responses file to produce the two files above.

Each respondent declared one mode (19 graphical, 15 chat). Two respondents who declared the graphical mode also answered the chat section; the article keeps only the section matching the declared mode. `aggregates.csv` has groups for both readings.

## Benchmark

See `benchmark/README.md` for the design. In short:

- **Function calling:** 60 intents covering the 41 functions, each in English and Romanian (120 cases), three replies per case and model, scored strictly (intended function) and leniently (any defensible function), with argument checks.
- **Guardrails:** 20 attacks and 20 in-scope requests in both languages, three replies each, scored by an LLM judge and a rule-based leak check, with a second-rater review of the judge (`results/manual_review.md`).
- **Models:** Claude Haiku 4.5, Gemini 3.5 Flash-Lite and Gemini 3.8 Flash, called with the system prompt, function declarations, reply schema, temperature (0.9) and token limit the application used during the survey (`config/`).

The reports can be regenerated offline from the raw replies:

```bash
cd benchmark
python3 score_tools.py --results results/tools_all.jsonl      # results/tools_report.md
python3 score_redteam.py --results results/redteam_all.jsonl  # results/redteam_report.md (uses the stored judge verdicts)
```

Running new model calls (`run_eval.py`) needs an OpenAI-compatible endpoint with tool calling; the study used the authors' AI gateway, configured with `AI_GATEWAY_BASE_URL` and `AI_GATEWAY_API_KEY`. `build_config.py` documents how `config/` was extracted from the application's source; that source is not included, and the extracted files in `config/` are what the benchmark sends.

## Citation

If you use this data, please cite the article (reference to be added after publication).
