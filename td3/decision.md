# TD3 Step 2 --- The outcomes and the decision (pair B)

DIA3-G5, pair B (Matéo, Thomas). Every figure below is read in
[`configuration-comparison.csv`](configuration-comparison.csv) (rebuilt by `python td3/build_td3.py` from the
repository root), or computed here from it. Frequencies are written "x of 20": they are observations of this batch of
twenty questions, not general error rates.

## 1. The use case and the cost of an error

**Use case: a figure shown to the customer** (a revenue amount in euro cents displayed in the customer's space).

| Cost | Value | Origin |
|---|---:|---|
| Cost of one wrong answer, E | 200 USD | Assumption of the sub-group, taken from Lecture 3, slide 33 (figure shown to the customer). No business owner gives us this cost in the course: it is not a measured cost |
| Cost of one abstention, A | 2 USD | Assumption from the same slide: a person answers the question by hand |

These are the values used by `td3/build_td3.py` (constants `E` and `A`).

## 2. The outcomes of each configuration

A right answer is a value equal to `td1/reference-td1.csv`; a wrong answer is another value; a question has no answer
when the model returns no value or when the vote abstains. Quorums are decided by `vote_k_sur_n` of
`kit-td1/skeleton-multi-llm-en.py`; a member with no value stays in n and does not vote; the vote does not read the
reference. The twenty lines of the day model (`td3/traces-day-model.csv`, replayed) are added to the TD1 traces.

| Line | Configuration | Right | Wrong | No answer | Questions concerned |
|---|---|---:|---:|---:|---|
| 1 | gpt-oss-20b alone | 17 of 20 | 3 of 20 | 0 of 20 | wrong: C02, C08, C11 |
| 2 | gpt-oss-120b alone | 19 of 20 | 1 of 20 | 0 of 20 | wrong: C17 |
| 3 | day model alone (`inclusionai/ling-3.0-flash-sante:free`) | 18 of 20 | 2 of 20 | 0 of 20 | wrong: C18, C19 |
| 4 | 2-of-3 quorum of TD2 (120b, Cohere, Qwen) | 16 of 20 | 0 of 20 | 4 of 20 | no answer: C10, C15, C17, C19 |
| 5 | 2-of-3 quorum of the day (120b, 20b, day model) | 20 of 20 | 0 of 20 | 0 of 20 | --- |
| 6 | TD2 routing rule (dashboard column) | 19 of 20 | 0 of 20 | 1 of 20 | no answer: C17 (L3 panel split) |

Pair B recomputed these outcomes independently of `build_td3.py` (a separate script that replays the same traces
with the same `vote_k_sur_n`): the six lines are identical.

## 3. The total cost per question

```
total cost per question = cost of the calls per question
                        + (wrong answers / 20) x 200 USD
                        + (questions with no answer / 20) x 2 USD
```

The cost of the calls is the API equivalent per question of `configuration-comparison.csv` (prices of the day,
`td3/day-prices.csv`, 2026-12-02). The real spend is a separate column and is never added.

| Line | API equivalent of the calls per question (USD) | Real spend (USD) | Errors: wrong / 20 x 200 | Abstentions: no answer / 20 x 2 | **Total cost per question (USD)** |
|---|---:|---:|---:|---:|---:|
| 1 | 0.00019942 | 0 | 3/20 x 200 = 30.00 | 0/20 x 2 = 0.00 | **30.00019942** |
| 2 | 0.00037668 | 0 | 1/20 x 200 = 10.00 | 0/20 x 2 = 0.00 | **10.00037668** |
| 3 | N/A (0/20 calls costed; known subtotal: none) | 0 | 2/20 x 200 = 20.00 | 0/20 x 2 = 0.00 | **N/A** (errors and abstentions: 20.00) |
| 4 | N/A (40/60 calls costed; known subtotal 0.02877207 / 20 = 0.00143860) | 0 | 0/20 x 200 = 0.00 | 4/20 x 2 = 0.40 | **N/A** (errors and abstentions: 0.40) |
| 5 | N/A (40/60 calls costed; known subtotal 0.01152213 / 20 = 0.00057611) | 0 | 0/20 x 200 = 0.00 | 0/20 x 2 = 0.00 | **N/A** (errors and abstentions: 0.00) |
| 6 | N/A (16/32 calls costed; known subtotal 0.00601713 / 20 = 0.00030086) | 0 | 0/20 x 200 = 0.00 | 1/20 x 2 = 0.10 | **N/A** (errors and abstentions: 0.10) |

Real spend: 0, with the evidence of `configuration-comparison.csv` (column `actual_spend_evidence`: Groq Free plan and
OpenRouter `:free` routes, no credit bought; OpenRouter `cost_native` = 0). A known subtotal covers only the costed
calls: it is not the cost of the configuration.

The cost of the calls is below 0.002 USD per question on every line where it is known, while one wrong answer costs
200 USD: for this use case, the errors and the abstentions decide, not the price of the model.

## 4. The recommendation

**Admissible configurations.** A figure shown to a customer needs a quorum or a deterministic check, for the fallback
too. Lines 1, 2 and 3 are one model with no check: excluded (and in this batch they give 3, 1 and 2 wrong answers of
20, that is 30.00, 10.00 and 20.00 USD of errors per question). Line 6 as costed is the dashboard column of the rule:
on L1 and L2 it calls one model alone, with no check, so it is excluded as well. The candidates are the two quorums,
lines 4 and 5.

**Recommended: line 5, the 2-of-3 quorum of the day** (`openai/gpt-oss-120b`, `openai/gpt-oss-20b`,
`inclusionai/ling-3.0-flash-sante:free`, k = 2).

- In this batch it gives 0 wrong answers of 20 and 0 questions with no answer of 20: errors and abstentions cost
  0.00 USD per question, against 0.40 USD for line 4 (4 abstentions of 20).
- Its total is N/A because the day model has no paid route of the exact same model (`td3/day-prices.csv`). Call x the
  unknown cost per question of the 20 day-model calls. Line 5 costs 0.00057611 + x per question. It stays cheaper than
  line 4 as long as 0.00057611 + x < 0.00143860 + 0.40, that is **x < 0.40086249 USD per question** (Cohere's unknown
  cost in line 4 only widens this margin). It stays cheaper than line 2, the best single model, as long as
  **x < 9.99980058 USD per question**: 0.00037668 + 1/20 x 200 = 0.00057611 + x, so x = 10.00037668 - 0.00057611
  (tipping point computed by `td3/build_td3.py`, analysed by pair C in `td3/analysis.md`).
- Order of magnitude, as an assumption and not a price of this model: if the 12958 input and 2527 output tokens of the
  day model were billed at the highest prices of our table (Qwen, 0.80 / 4.00 USD per million), they would cost
  (12958 x 0.80 + 2527 x 4.00) / 1,000,000 = 0.02047440 USD for 20 questions, 0.00102372 USD per question: about
  400 times below the 0.40 USD margin.

**Its check.** The check is the 2-of-3 vote itself (`vote_k_sur_n`, strict majority, one vote per model, final
attempt). When the vote abstains, no single model takes over: the question goes to a person who answers by hand
(2 USD), so the fallback is never an unchecked model. A zero amount is re-checked by code before display (count the
customers that match the filter, as the delta query did for C02 in `td2/wrong-consensus/`).

**What this recommendation does not cover.**

- Two of the three members are gpt-oss models of the same family: an error they share would pass the vote. In this
  batch they disagree on C02, C08, C11 (20b wrong) and C17 (120b wrong), so the day model settled those questions;
  on C18 and C19 the day model is the one that is wrong, and the two gpt-oss models outvote it.
- The day model lines are replayed, and the day model is served on a free route only, with no paid endpoint: no price,
  no service commitment.
- 0 wrong of 20 is an observation of this batch; the 95 % Wilson interval of this frequency is 0 % to 16.1 %
  (`td3/analysis.md`). Read again at the upper bound, the errors of line 5 would cost 0.16113 x 200 = 32.23 USD per
  question; gpt-oss-120b alone read at its own upper bound (1 of 20: 23.6 %) would cost 0.23614 x 200 = 47.23 USD per
  question: the recommendation holds when both lines are read at their upper bounds.
- The configuration depends on `openai/gpt-oss-120b`; the modified case of the day (`td3/modified-case.md`) shows what
  happens when it is withdrawn.
