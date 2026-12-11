# Cross-review by pair C --- TD3

- **Reviewer:** Pierre-Louis (pair C).
- **Reviewed:** pair A's configuration table `td3/configuration-comparison.csv`, its cost detail `td3/cost-detail.csv`
  and the call computed by hand in `td3/README.md`.

## Recomputed

**One cost line by hand: line 2, gpt-oss-120b alone**, from the twenty cells `groq:openai/gpt-oss-120b:C01` to `:C20`
of `td1/traces-td1.csv` (lines 24 to 43 of `td3/cost-detail.csv`) and the price of `td3/day-prices.csv` line 2
(0.33 / 0.71 USD per million tokens, dated 2026-12-02):

```
input tokens  = 12814,  output tokens = 4655
API equivalent = (12814 x 0.33 + 4655 x 0.71) / 1,000,000 = (4228.62 + 3305.05) / 1,000,000 = 0.00753367 USD
per question   = 0.00753367 / 20 = 0.00037668 USD
```

**The call of `td3/README.md`** (C01, gpt-oss-120b, 638 in, 101 out): (638 x 0.33 + 101 x 0.71) / 1e6 = 0.00028225 USD.

**The six lines with an independent script**, `python td3/analysis.py` (pair C), which reads the traces, the prices of
the day and the vote of `kit-td1/skeleton-multi-llm-en.py` without using `build_td3.py`.

## Found

1. Line 2: 0.00753367 USD and 0.00037668 USD per question, the same as the table. The call of the README: the same.
2. Lines 1 to 5: attempts, access failures, coverage, known subtotal and right / wrong / no answer are the same in both
   scripts.
3. Line 6 differed. Our first version of `analysis.py` applied the "customer figure" column of the TD2 rule (2-of-3
   panel on every level: 62 attempts, coverage 30/60, known subtotal 0.011586 USD, 19 / 0 / 1). Pair A applies the
   rule as `build_td3.py` codes it: L1 Cohere alone, L2 gpt-oss-120b alone, L3 2-of-3 panel (33 attempts, coverage
   16/32, known subtotal 0.00601713 USD, 19 / 0 / 1). Both read the same rule; the outcomes are the same, the costs
   are not. The checklist of Step 4 asks that line 6 is the rule of the repository as the code applies it.

## Fixed

- Finding 3: `td3/analysis.py` now uses pair A's line 6 (commit `d2e896a`, PR #21); `td3/analysis.md` says which models
  line 6 calls on each level. `td3/decision.md` already excludes line 6 for a customer figure because L1 and L2
  have no check in that column.
- Findings 1 and 2: nothing to fix.

Commits: before the review `4caee6e` (pair A's table); after the review `d2e896a` (PR #21).
