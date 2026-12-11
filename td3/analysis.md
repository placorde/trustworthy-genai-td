# TD3 step 3 --- Analysis (pair C)

DIA3-G5, 11/12/2026, data of the day (prices of 02/12/2026, day model `inclusionai/ling-3.0-flash-sante:free`,
replayed). Every figure below is printed by:

```powershell
python td3/analysis.py
```

which writes [`analysis-figures.md`](analysis-figures.md). It reads `td1/traces-td1.csv`, `td3/traces-day-model.csv`,
`td3/day-prices.csv`, `td1/reference-td1.csv`, calls `vote_k_sur_n` of `kit-td1/skeleton-multi-llm-en.py`, and takes
the use case and its two costs from [`use-case.json`](use-case.json).

> **Provisional until pair B's decision.** `use-case.json` holds the Lecture 3 example costs (figure shown to the
> customer, 200 USD per error, 2 USD per abstention). When `td3/decision.md` fixes the use case and its costs,
> they are written into `use-case.json` and the command above is run again: every figure below follows.

## 1. Formulas (written before the figures)

- One call: `(input tokens x input price + output tokens x output price) / 1,000,000`, prices of the day in USD
  per million tokens. Calls per question = configuration total / 20 questions asked.
- Total cost per question of a configuration:
  `T = calls per question + (wrong / 20) x E + (no answer / 20) x A`, with E the cost of an error and A the cost of
  an abstention.
- Tipping point between configurations 1 and 2, E moving: `T1 = T2`, so
  `E* = [(c2 - c1) + (a2 - a1)/20 x A] / [(w1 - w2)/20]`. Below E*, the configuration with more wrong answers is
  cheaper; above E*, the one with fewer.
- When a configuration's call cost is N/A (a member has no documented paid price), the moving number is that
  unknown cost X per question: `known subtotal/20 + X + risk = T(reference configuration)`, solved for X.
- 95 % Wilson interval of a frequency of `w` wrong out of `n = 20`, `p = w/n`, `z = 1.96`:
  `centre = (p + z²/2n) / (1 + z²/n)`, `half-width = z·sqrt(p(1-p)/n + z²/4n²) / (1 + z²/n)`.
- Decision read again at the upper bound `p_hi`: errors per question `= p_hi x E`.

## 2. Figures used (from [`analysis-figures.md`](analysis-figures.md))

| Line | Configuration | Calls USD / question | Wrong | No answer | Total USD / question (E = 200, A = 2) |
|---|---|---|---|---|---|
| 1 | gpt-oss-20b alone | 0.000199 | 3 of 20 | 0 of 20 | 30.0002 |
| 2 | gpt-oss-120b alone | 0.000377 | 1 of 20 | 0 of 20 | 10.0004 |
| 3 | day model alone | N/A (coverage 0/20) | 2 of 20 | 0 of 20 | N/A (errors part 20.00) |
| 4 | TD2 2-of-3 (120b, Cohere, Qwen) | N/A (coverage 40/60, known subtotal 0.028772 for 20 q) | 0 of 20 | 4 of 20 | N/A (errors + abstentions 0.40) |
| 5 | day 2-of-3 (120b, 20b, day model) | N/A (coverage 40/60, known subtotal 0.011522) | 0 of 20 | 0 of 20 | N/A (0.00) |
| 6 | TD2 routing rule | N/A (coverage 16/32, known subtotal 0.006017) | 0 of 20 | 1 of 20 | N/A (0.10) |

Line 4 is the TD2 result again (16 correct, 0 wrong, 4 abstentions, `td2/vote/vote-table-td1.md`). Line 6 applies
the TD2 rule as in pair A's table (`td3/configuration-comparison.csv`): L1 Cohere alone, L2 gpt-oss-120b alone,
L3 2 of 3 among gpt-oss-20b, gpt-oss-120b, Dots (`td2/routing/routing-rule.json`). Lines 1 to 6 match pair A's
attempts, coverage, subtotals and outcomes.

## 3. Tipping points

**TP1 --- costed on both sides, the number that moves is the cost of an error E.** Line 1 (gpt-oss-20b alone)
against line 2 (gpt-oss-120b alone). Line 2 costs `0.000377 - 0.000199 = 0.000177` USD more in calls per question,
avoids `3 - 1 = 2` wrong answers out of 20 and has the same abstentions (0 of 20). Equal totals:
`2/20 x E = 0.000177`, so **E\* = 0.0018 USD per error**. Under 0.0018 USD per error, gpt-oss-20b alone is cheaper;
above, gpt-oss-120b alone. Any use case where an error costs more than a fifth of a cent, ours included
(200 USD), is on the gpt-oss-120b side: the call price is negligible against the error.

**TP2 --- the number that moves is the unknown price of the free routes X.** Line 5 (day quorum) has 0 wrong and
0 abstentions but its total is N/A: the day model has no paid route (`day-prices.csv`: "no endpoint serves this
model"). Equal totals with line 2: `0.000576 + X + 0/20 x 200 + 0/20 x 2 = 10.000377`, so **X\* = 9.9998 USD per
question**. Line 5 is cheaper than gpt-oss-120b alone as long as the day model's calls cost less than about
10 USD per question; at the prices of the day, the most expensive costed call of the traces is 0.0015 USD
(Qwen on C19, 659 input and 251 output tokens at 0.80 / 4.00 USD per million). For line 4 the
same equation gives X\* = 9.5989 USD. The decision between one model and a quorum therefore does not depend on the
missing prices, only on the cost of an error: with E = 200 USD, avoiding 1 wrong answer in 20 is worth 10 USD per
question.

## 4. Uncertainty on twenty questions

| Configuration | Wrong | Observed | 95 % interval (Wilson) | Errors USD / question at the upper bound |
|---|---|---|---|---|
| 1 gpt-oss-20b alone | 3 of 20 | 15 % | 5.2 % to 36.0 % | 72.08 |
| 2 gpt-oss-120b alone | 1 of 20 | 5 % | 0.9 % to 23.6 % | 47.23 |
| 3 day model alone | 2 of 20 | 10 % | 2.8 % to 30.1 % | 60.21 |
| 4, 5, 6 quorums and rule | 0 of 20 | 0 % | 0 % to 16.1 % | 32.23 |

**The decision read again at the upper bound.** A quorum with 0 wrong out of 20 can still have a true rate up to
16.1 %, i.e. 0.161 x 200 = 32.23 USD of errors per question.
- Compared with gpt-oss-120b alone at its own upper bound (23.6 %, 47.23 USD), the quorum stays cheaper: the
  recommendation holds when both are read at the bound.
- Compared with gpt-oss-120b at its observed 1 of 20 (10.00 USD), it does not: 32.23 > 10.00.
- The two intervals overlap (0-16.1 % and 0.9-23.6 %): twenty questions do not prove that the quorum makes fewer
  errors than gpt-oss-120b alone. What the batch shows is that the quorum turned the wrong answer of gpt-oss-120b
  (C17) into a correct one or an abstention, and that a customer figure needs a check whatever the model, which is
  why the decision keeps the reference SQL as the deterministic check.

## 5. Limits

1. The twenty questions are not independent (they share the same age, period and product conventions, C15-C19
   combine C01-C14 filters) and are not drawn from real traffic: they are a test bench written for the lab.
2. The reference values exist only on this test bench (`td1/reference-td1.csv`, checked against the published
   values). In production a new question has no reference: the check must be the deterministic SQL of the rule or a
   human review, not a comparison with a known answer.
3. The day model's twenty lines are **replayed** (`nature = replay`, `td3/traces-day-model.csv`): their tokens and
   values come from another run, they are not a consumption of the day.
4. Twenty questions give no general error rate (section 4: the intervals are wide and overlap), no permanent
   ranking of the models, and no error bound guaranteed by a quorum: a shared wrong value can win a vote (TD2:
   C02 = 0 for gpt-oss-20b and Cohere), and two panel members of the same family (gpt-oss) can fail together.
5. Costs: Cohere, Dots and the day model have no documented paid price for the exact same model, so lines 3 to 6
   are N/A with a known subtotal only; the prices are those of 02/12/2026 and change (two of them changed since
   05/10/2026). Real spend is 0 only on the free plans used, never added to the API equivalent.
6. One sample per question at temperature 0: run-to-run variation was not measured. The costs of an error and of
   an abstention are business inputs (provisional here, see the note at the top), not measurements.
