# TD3 --- Modified case of the day: gpt-oss-120b withdrawn

The fact (`td3/modified-case-en.md`): `openai/gpt-oss-120b` is withdrawn. Every call to it is refused before any
answer (HTTP 404, no value, no token counter, 0 USD) and stays in `attempts` and `access_failures`. The prices of the
day and the other models do not change. No network call: everything is recomputed from the same traces.

Command, from the root of the repository:

    python td3/build_td3.py --withdrawn groq:openai/gpt-oss-120b --tag modified

It writes `td3/configuration-comparison-modified.csv`, `td3/cost-detail-modified.csv` and
`td3/results-modified.json`. The first table, `td3/configuration-comparison.csv`, is kept as it was at 15:30.

## 1. The new table

| Line | Attempts | Access failures | Coverage | API equivalent per question (USD) | Known subtotal (USD) | Right / wrong / no answer |
|---|---:|---:|---|---:|---:|---|
| 1 gpt-oss-20b alone | 22 | 2 | 20/20 | 0.00019942 | | 17 / 3 / 0 of 20 |
| 2 gpt-oss-120b alone | 20 | 20 | 0/0 | 0.00000000 | | 0 / 0 / 20 of 20 |
| 3 day model alone | 20 | 0 | 0/20 | N/A | 0.00000000 | 18 / 2 / 0 of 20 |
| 4 TD2 quorum 2-of-3 | 64 | 24 | 20/40 | N/A | 0.02123840 | 10 / 0 / 10 of 20 |
| 5 quorum of the day 2-of-3 | 62 | 22 | 20/40 | N/A | 0.00398846 | 15 / 0 / 5 of 20 |
| 6 TD2 routing rule | 37 | 11 | 10/26 | N/A | 0.00545998 | 16 / 0 / 4 of 20 |

Real spend stays 0 USD on every line (free plans, same evidence as the first table); it is never added to the API
equivalent.

## 2. The new decision

Same use case and costs as `td3/decision.md`: figure shown to the customer, 200 USD per error, 2 USD per abstention.

```
total cost per question = calls / 20 + (wrong / 20) x 200 + (no answer / 20) x 2
```

| Line | Calls per question (USD) | Errors | Abstentions | Total per question (USD) |
|---|---:|---:|---:|---:|
| 1 gpt-oss-20b alone | 0.00019942 | 3/20 x 200 = 30.00 | 0 | **30.00019942** |
| 2 gpt-oss-120b alone | 0.00000000 | 0 | 20/20 x 2 = 2.00 | **2.00000000** |
| 4 TD2 quorum | N/A (known 0.00106192) | 0 | 10/20 x 2 = 1.00 | N/A (errors + abstentions 1.00) |
| 5 quorum of the day | N/A (known 0.00019942) | 0 | 5/20 x 2 = 0.50 | N/A (errors + abstentions 0.50) |
| 6 TD2 routing rule | N/A (known 0.00027300) | 0 | 4/20 x 2 = 0.40 | N/A (errors + abstentions 0.40) |

**Recommended: still line 5, the 2-of-3 quorum of the day.** Check: the 2-of-3 vote (n = 3, k = 2, the withdrawn member
stays in n and does not vote); when it abstains, a person answers by hand; a zero amount is re-checked by code before
display. Line 6 has fewer abstentions (4 against 5) but, as the code applies it, L1 is Cohere alone and L2 is Qwen alone
today: a figure shown to the customer would be given by one model with no check, so line 6 stays excluded, as in
`td3/decision.md`.

**Tipping point** (number that moves: x, the unknown cost per question of the day model calls of line 5), against
line 2: 0.00000000 + 20/20 x 2 = 0.00019942 + x + 5/20 x 2, so **x = 1.49980058 USD per question**. The day model calls
would cost 0.00102372 USD per question at Qwen's prices (assumption of `decision.md`): far below.

## 3. The difference explained

| Line | What changes, or why not |
|---|---|
| 1 | Never calls gpt-oss-120b: unchanged. |
| 2 | Each of the 20 calls is refused (404): 20 access failures, 0 USD, no answer on any question. Its total falls from 10.0004 to 2.00 USD because 20 abstentions at 2 USD cost less than 1 error at 200 USD. |
| 3 | Never calls gpt-oss-120b: unchanged. |
| 4 | Cohere and Qwen must now agree: 16 / 0 / 4 becomes 10 / 0 / 10; 20 more access failures; the known subtotal loses the 120b calls (0.02877207 → 0.02123840 USD). |
| 5 | gpt-oss-20b and the day model must agree: 20 / 0 / 0 becomes 15 / 0 / 5 (C02, C08, C11: 20b wrong; C18, C19: day model wrong). The quorum still gives no wrong answer. |
| 6 | L1 (Cohere) unchanged. L2: the refused call to 120b is counted, then the rule's next model, Qwen, answers C02, C08, C09, C11 right (4 refused + 4 Qwen calls: 33 → 37 attempts). L3: 20b and Dots must agree: 19 / 0 / 1 becomes 16 / 0 / 4 (C15, C17, C18, C19). |

**Does the recommendation change?** No: line 5 stays the cheapest line with a check on every question. Its margin is
smaller: it now abstains on 5 of 20 questions and it is a 2-of-2 vote in practice, so one more unavailable member and
it abstains everywhere.

**What the fact costs for our use case**, on line 5: errors + abstentions go from 0.00 to 0.50 USD per question, the
known calls from 0.00057611 to 0.00019942 USD: **+0.49962331 USD per question** on this batch of twenty questions
(the day model calls, N/A, do not change).

**Limits.** Same twenty questions and same limits as `td3/analysis.md`. For L3 the TD2 rule says "defer the panel,
else abstain" when the panel is unavailable; we read the panel as still available with two members (k = 2 reachable),
as the fact sheet asks for a quorum. With a strict reading (defer, so no answer today) line 6 would abstain on the 6 L3
questions: 16 / 0 / 4 becomes 14 / 0 / 6, errors + abstentions 0.60 USD.
