# TD3 --- Quantify and decide (11 December 2026)

DIA3-G5. No new network call: everything is computed from `td1/traces-td1.csv`, `td1/reference-td1.csv`, the vote of
`kit-td1/skeleton-multi-llm-en.py`, the TD2 routing rule and the data of the day. Report: [`reports/td3.md`](reports/td3.md).

## Rebuild (from the repository root, standard library only)

    python td3/build_td3.py
    python td3/write_docs.py

(With uv: `uv run python td3/build_td3.py`.) Modified case of the day: see `td3/modified-case.md` for its command.

## Files

| Path | Content |
|---|---|
| `day-prices.csv`, `traces-day-model.csv`, `traces-day-model.jsonl`, `modified-case-en.md` | data of the day, as received |
| `build_td3.py` | computes the configuration table, the outcomes, the decision figures, the tipping point and the interval |
| `write_docs.py` | writes the Markdown files below from the outputs of `build_td3.py` |
| `configuration-comparison.csv` | Step 1: six configurations, two cost columns, coverage, right / wrong / no answer |
| `cost-detail.csv` | one line per call of each configuration: trace file, cell, attempt, tokens, price line, cost |
| `results.json` | per-question outcome of each configuration, totals, tipping point, interval |
| `decision.md` | Step 2: use case, costs, total cost per question, recommendation and its check |
| `analysis.md` | Step 3: tipping point, 95 % interval, limits |
| `slides.md` | the three slides |
| `review-A.md`, `review-B.md`, `review-C.md` | cross-review of each pair's work |
| `modified-case.md`, `configuration-comparison-modified.csv` | Step 5 |
| `slide3-sources.md` | Step 6: each figure of slide 3 and its evidence |

## One call computed by hand

Question C01, model `openai/gpt-oss-120b`, trace `td1/traces-td1.csv`, cell `groq:openai/gpt-oss-120b:C01`, attempt 1.
Input tokens 638, output tokens 101 (on Groq the reasoning tokens are already inside `tokens_completion`).
Prices of the day: 0.33 USD per million input tokens, 0.71 USD per million output tokens (td3/day-prices.csv line 2).

    (638 x 0.33 + 101 x 0.71) / 1,000,000 = 0.00028225 USD

The same value is in `td3/cost-detail.csv` for this cell.
