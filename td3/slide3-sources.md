# Slide 3 --- each figure and its evidence

Slide 3 is the last section of [`slides.md`](slides.md). Every path is from the root of the repository. The commands
print the figures: `python td3/build_td3.py` (table, tipping point, interval) and `python td3/analysis.py` (writes
`td3/analysis-figures.md`). Prices: `td3/day-prices.csv`, dated 2026-12-02, source https://console.groq.com/docs/models.

| Figure on the slide | Value | Evidence | Inputs |
|---|---|---|---|
| Cost of an error E | 200 USD | `td3/decision.md` line 14; `td3/use-case.json` | assumption of the sub-group, Lecture 3 slide 33 |
| Cost of an abstention A | 2 USD | `td3/decision.md` line 15; `td3/use-case.json` | assumption, same slide |
| Line 2 right / wrong / no answer | 19 / 1 / 0 of 20 | `td3/configuration-comparison.csv` line 3 (columns correct, incorrect, abstentions) | wrong on C17: `td1/traces-td1.csv`, cell `groq:openai/gpt-oss-120b:C17` against `td1/reference-td1.csv` C17 |
| **Line 2 API equivalent per question** | **0.00037668 USD** | `td3/configuration-comparison.csv` line 3, column `api_equivalent_per_question_usd_ex_tax`; recomputed in `td3/review-C.md` | trace lines: `td1/traces-td1.csv`, the 20 cells `groq:openai/gpt-oss-120b:C01` to `:C20`, listed with their tokens in `td3/cost-detail.csv` lines 24 to 43 (12814 input, 4655 output tokens); price line `td3/day-prices.csv` line 2, 0.33 / 0.71 USD per million, dated 2026-12-02: (12814 x 0.33 + 4655 x 0.71) / 1e6 / 20 |
| Line 2 real spend | 0 USD | `td3/configuration-comparison.csv` line 3, columns `actual_spend_usd_ex_tax`, `actual_spend_evidence` | Groq Free plan, `td1/five-model-summary-en.csv` column `access_used` |
| Line 2 total cost per question | 10.00037668 USD | `td3/decision.md` section 3 table; `python td3/build_td3.py` (line "2 gpt-oss-120b alone ... total/q=10.0004") | 0.00037668 + 1/20 x 200 + 0/20 x 2 |
| Line 4 right / wrong / no answer | 16 / 0 / 4 of 20 | `td3/configuration-comparison.csv` line 5 | votes per question: `td3/results.json`, key `lines` → `4 TD2 quorum 2-of-3` → `outcome` |
| Line 4 API equivalent | N/A (40/60 calls costed) | `td3/configuration-comparison.csv` line 5, columns `coverage`, `api_equivalent_usd_ex_tax` | Cohere has no dated paid price (`td3/day-prices.csv`) |
| Line 4 errors + abstentions | 0.40 USD | `td3/decision.md` section 3 table | 0/20 x 200 + 4/20 x 2 |
| Line 5 right / wrong / no answer | 20 / 0 / 0 of 20 | `td3/configuration-comparison.csv` line 6 | `td3/results.json` → `5 quorum of the day 2-of-3` → `outcome`; day model rows: `td3/traces-day-model.csv` (replay) |
| Line 5 API equivalent | N/A (40/60 calls costed) | `td3/configuration-comparison.csv` line 6, column `coverage` | the day model has no dated paid price (`td3/day-prices.csv`) |
| Line 5 known subtotal per question | 0.00057611 USD | `td3/decision.md` line 55; `td3/configuration-comparison.csv` line 6, `known_subtotal_usd_ex_tax` 0.01152213 / 20 | `td3/cost-detail.csv` lines 128 to 189 (62 calls: the 120b and 20b cells at price lines 2 and 3; the 20 day-model rows are N/A) |
| Line 5 real spend | 0 USD | `td3/configuration-comparison.csv` line 6 | free plans, as line 2 |
| Line 5 errors + abstentions | 0.00 USD | `td3/decision.md` section 3 table | 0/20 x 200 + 0/20 x 2 |
| Tipping point x (line 5 against line 2) | 9.99980058 USD per question | `td3/decision.md` line 82; `python td3/build_td3.py` (line "tipping: ... 9.999800577"); `td3/analysis-figures.md` line 20 | 0.00037668 + 1/20 x 200 = 0.00057611 + x |
| Margin against the TD2 quorum | 0.40086249 USD per question | `td3/decision.md` line 80 | 0.00057611 + x < 0.00143860 + 0.40 |
| Day model billed at Qwen's prices | 0.00102372 USD per question | `td3/decision.md` line 86 | `td3/traces-day-model.csv` (12958 input, 2527 output tokens); `td3/day-prices.csv` line 4 (0.80 / 4.00, 2026-12-02), an assumption |
| Wilson interval, 0 wrong of 20 | 0 % to 16.1 % | `td3/analysis-figures.md` line 32; `python td3/build_td3.py` ("wilson: 0.0 0.1611") | z = 1.96, n = 20 |
| Errors at the upper bound, line 5 | 32.23 USD per question | `td3/analysis-figures.md` line 32; `td3/decision.md` line 102 | 0.16113 x 200 |
| Wilson upper bound, 1 wrong of 20 | 23.6 % | `td3/analysis-figures.md` line 29 | z = 1.96, n = 20 |
| Errors at the upper bound, line 2 | 47.23 USD per question | `td3/analysis-figures.md` line 29; `td3/decision.md` line 103 | 0.23614 x 200 |
