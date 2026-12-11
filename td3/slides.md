# TD3 --- The three slides (DIA3-G5)

Figures from `td3/configuration-comparison.csv` (rebuilt by `python td3/build_td3.py`), `td1/traces-td1.csv`,
`td3/traces-day-model.csv` and `td3/decision.md`. Frequencies are observations of this batch of twenty questions.

---

## Slide 1 --- The models compared

Models x questions: `ok` = value equal to `td1/reference-td1.csv`; `X` = wrong value; `inv` = invalid SQL, no value.
Last attempt of each model. Day model lines are replayed (`td3/traces-day-model.csv`).

| Question (family) | gpt-oss-120b | gpt-oss-20b | Qwen 27B | Cohere | Dots | Day model |
|---|---|---|---|---|---|---|
| C01, C03-C07, C12-C14, C20 (L1: period, product) | ok x 10 | ok x 10 | ok x 10 | ok x 10 | ok x 10 | ok x 10 |
| C02 (L2: age at a date) | ok | X | ok | X | X | ok |
| C08 (L2) | ok | X | ok | X | ok | ok |
| C09 (L2) | ok | ok | ok | X | X | ok |
| C11 (L2) | ok | X | ok | X | X | ok |
| C10 (L3: age at the order) | ok | ok | X | X | ok | ok |
| C15 (L3: combined) | ok | ok | X | X | X | ok |
| C16 (L3) | ok | ok | X | ok | ok | ok |
| C17 (L3) | X | ok | X | X | inv | ok |
| C18 (L3) | ok | ok | ok | X | X | X |
| C19 (L3) | ok | ok | X | X | X | X |
| **Right answers** | **19 of 20** | **17 of 20** | **15 of 20** | **11 of 20** | **13 of 20** | **18 of 20** |

**Cause of the failures.** All six models are right on the ten period and product questions. 24 of the 25 failures
of the five TD1 models are on the completed-age filter (age at a date, age at the order, or a combination that
contains one); the 25th is Dots on C17, an invalid SQL (syntax error) with no value (`td1/five-model-summary-en.csv`). The day model fails on C18 and C19, two combined questions; its SQL was not
analysed (replayed lines). Example C02: gpt-oss-20b
shifts the birth-date window by 25 years, Cohere writes an impossible condition (`td2/wrong-consensus/case-C02.md`).

**Dated price of each paid route** (`td3/day-prices.csv`, USD per million tokens, input / output):

| Model | Route | Price | Date, source |
|---|---|---|---|
| openai/gpt-oss-120b | Groq Developer | 0.33 / 0.71 (updated) | 2026-12-02, console.groq.com/docs/models |
| openai/gpt-oss-20b | Groq Developer | 0.17 / 0.36 (updated) | 2026-12-02, console.groq.com/docs/models |
| qwen/qwen3.8-27b | Groq Developer | 0.80 / 4.00 (unchanged) | 2026-12-02, console.groq.com/docs/models |
| Cohere north-mini-code, Dots3-Note, day model ling-3.0-flash-sante | free route only | N/A: no paid route of the exact same model | 2026-10-14 / 2026-12-02, `td3/day-prices.csv` |

---

## Slide 2 --- The quorum and the wrong consensus

**The decisions of the vote** (`vote_k_sur_n`, k = 2 of n = 3):

| Panel | Right | Wrong | No answer (abstentions) |
|---|---:|---:|---:|
| Without the day model: quorum of TD2 (120b, Cohere, Qwen) | 16 of 20 | 0 of 20 | 4 of 20: C10, C15, C17, C19 |
| With the day model: quorum of the day (120b, 20b, day model) | 20 of 20 | 0 of 20 | 0 of 20 |

An abstention is not a detected error: the vote abstains when no value reaches k = 2 votes, and the threshold k is not
the number of votes obtained. With the day model, the three members disagree only one at a time: 20b is outvoted on
C02, C08, C11; 120b on C17; the day model on C18, C19.

**The wrong consensus: C02, a real case of our TD1 batch** (`td2/wrong-consensus/case-C02.md`).

- Reference 590320 cents. gpt-oss-20b and Cohere both return **0**, for two different bugs (a window shifted by 25
  years; reversed comparisons that make the condition impossible).
- In the TD2 panel only Cohere returns 0: 590320 wins 2 of 3. In a 2-of-3 panel holding gpt-oss-20b and Cohere, the
  vote would return 0 as a consensus: the vote cannot see that both are wrong.
- **What would have detected it:** a deterministic check, not a bigger quorum. The delta query
  (`td2/wrong-consensus/delta.sql`) finds 6 customers aged exactly 25 whose revenue adds up to 590320: a total of 0
  with 6 matching customers is impossible. The 3-of-5 quorum only abstains (2 votes for 590320, 2 for 0).

---

## Slide 3 --- The recommended configuration: a figure shown to the customer

**Cost of an error: 200 USD; cost of an abstention: 2 USD** (assumptions from Lecture 3, slide 33; no business owner
gives these costs in the course).

**Recommended: the 2-of-3 quorum of the day** (gpt-oss-120b, gpt-oss-20b, ling-3.0-flash-sante), line 5.
**Check:** the 2-of-3 vote; when it abstains, a person answers by hand (no unchecked fallback model); a zero amount
is re-checked by code (count of matching customers) before display.

| Line | Right / wrong / no answer | API equivalent per question | Real spend | Total cost per question |
|---|---|---:|---:|---:|
| 2 gpt-oss-120b alone (excluded: no check) | 19 / 1 / 0 of 20 | 0.00037668 USD | 0 USD | 10.00037668 USD |
| 4 quorum of TD2 | 16 / 0 / 4 of 20 | N/A (40/60 calls costed) | 0 USD | N/A; errors + abstentions 0.40 USD |
| **5 quorum of the day** | **20 / 0 / 0 of 20** | **N/A (40/60 calls costed; known 0.00057611 USD)** | **0 USD** | **N/A; errors + abstentions 0.00 USD** |

**Tipping point.** The number that moves is x, the unknown cost per question of the day model calls:
0.00037668 + 1/20 x 200 = 0.00057611 + x, so **x = 9.99980058 USD per question**. Below it, the quorum of the day is
cheaper than gpt-oss-120b alone; above it, the single model is. Against the quorum of TD2 the margin is
x < 0.40086249 USD. Billed at Qwen's prices (an assumption), the day model would cost 0.00102372 USD per question: far
below both.

**Uncertainty.** 0 wrong of 20 gives a 95 % Wilson interval of **0 % to 16.1 %**. At the upper bound, the errors would
cost 0.16113 x 200 = 32.23 USD per question; gpt-oss-120b alone at its own upper bound (1 of 20: 23.6 %) would cost
0.23614 x 200 = 47.23 USD: the recommendation holds when both are read at their upper bounds.

**What our work does not cover.** The twenty questions are not independent and are not drawn from real traffic; the
reference values exist only on this test bench; the day model lines are replayed and the model has no paid route; two
members are gpt-oss models of the same family; twenty questions give no general error rate, no permanent ranking and
no error bound guaranteed by a quorum; the human work around the system is not costed.
