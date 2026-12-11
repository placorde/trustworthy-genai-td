# TD3 report --- DIA3 / DIA3-G5

Quantify and decide, 11 December 2026. No new model call: every figure comes from the TD1 traces
(`td1/traces-td1.csv`, `td1/reference-td1.csv`), the vote of `kit-td1/skeleton-multi-llm-en.py`, the TD2 routing rule
(`td2/routing/`) and the data of the day (`td3/day-prices.csv`, `td3/traces-day-model.csv`). Rebuild from the root:
`python td3/build_td3.py` (see [`../README.md`](../README.md)).

**Replayed and synthetic examples.** The 20 rows of the day model (`inclusionai/ling-3.0-flash-sante:free`) are
replayed rows given with the data of the day (`nature = replay`): they are not a consumption of the day. The calls of
the modified case are synthetic: each call to gpt-oss-120b is written as refused (HTTP 404, 0 USD) by
`build_td3.py --withdrawn`, no request was sent.

## Work done

| Step | Pair | Result | Files |
|---|---|---|---|
| 1. Configuration table at the prices of the day | A | six lines, two cost columns, coverage, right / wrong / no answer; one call by hand | `configuration-comparison.csv`, `cost-detail.csv`, `build_td3.py`, `README.md` |
| 2. Outcomes and decision | B | figure shown to the customer, E = 200 USD, A = 2 USD; recommended: quorum of the day 2-of-3; three slides | `decision.md`, `slides.md` |
| 3. Analysis | C | tipping points, Wilson 95 % intervals, decision read at the upper bound, six limits | `analysis.md`, `analysis.py`, `analysis-figures.md` |
| 4. Cross-review | A → B, B → C, C → A | each review names reviewers, recomputed items, findings and fixes | `review-A.md`, `review-B.md`, `review-C.md` |
| 5. Modified case: gpt-oss-120b withdrawn | | new table, new decision, difference explained | `modified-case.md`, `configuration-comparison-modified.csv` |
| 6. Slide 3 and its evidence | C | one line per figure, with its path and, for one cost, its trace lines and dated price line | `slide3-sources.md` |

## Results

- **Table** (prices of 2026-12-02): gpt-oss-20b alone 17 / 3 / 0 of 20 at 0.00019942 USD per question; gpt-oss-120b
  alone 19 / 1 / 0 at 0.00037668 USD; day model alone 18 / 2 / 0, N/A; TD2 quorum 16 / 0 / 4, N/A; quorum of the day
  20 / 0 / 0, N/A (known 0.00057611 USD per question, 40/60 calls costed); TD2 routing rule 19 / 0 / 1, N/A. Real spend
  is 0 USD on every line (free plans).
- **Decision:** for a figure shown to the customer, an error costs 200 USD and the calls cost less than 0.002 USD per
  question: errors and abstentions decide. Recommended: the quorum of the day (check: 2-of-3 vote, a person answers when
  it abstains, a zero amount is re-checked by code). It stays cheaper than gpt-oss-120b alone (10.0004 USD per question)
  while its unpriced calls cost less than 9.9998 USD per question.
- **Uncertainty:** 0 wrong of 20 gives 0 % to 16.1 % (32.23 USD per question of errors at the upper bound) against
  0.9 % to 23.6 % for gpt-oss-120b alone (47.23 USD): the recommendation holds at the upper bounds, but the intervals
  overlap, so twenty questions do not prove that the quorum makes fewer errors.
- **Modified case:** without gpt-oss-120b, line 2 abstains everywhere (2.00 USD per question), the quorum of the day
  falls to 15 / 0 / 5 and stays recommended; the fact costs +0.50 USD per question for our use case.

## Successes and failures

- The two independent scripts (`build_td3.py`, pair A; `analysis.py`, pair C) give the same six lines. The TD2 quorum
  line gives again the TD2 result (16 / 0 / 4, `td2/vote/vote-table-td1.md`).
- Failure found by the review: line 6 was first computed by pair C with the "customer figure" column of the rule
  (panel on every level) and by pair A with the code of the rule (one model on L1 and L2). Fixed by aligning on the
  code (`review-C.md`). Pair B corrected a rounding of the upper bound (47.20 → 47.23 USD, `review-B.md`).

## Causes and hypotheses

- The quorum of the day avoids every error of this batch because the wrong values of its members never coincide:
  20b is wrong on C02, C08, C11, 120b on C17, the day model on C18, C19. Two wrong values did coincide elsewhere
  (C02: 20b and Cohere give 0; C19: Cohere and Dots give 71640): a panel holding these pairs would give a wrong
  consensus.
- The day model has no paid route of the exact same model, so no total of a line using it is known: the decision
  rests on the tipping point x, not on a total.

## Limits

Twenty questions, not independent and not drawn from real traffic; reference values that exist only on this test
bench; replayed rows for the day model; two gpt-oss members in the quorum of the day; no general error rate, no
ranking and no error bound guaranteed by a quorum; costs of an error and of an abstention assumed from Lecture 3,
not given by a business owner; one sample per question, run-to-run variation not measured.

## Contributions

- Pair A (Robin, Raphaël): configuration table, cost detail, call by hand, review of pair B.
- Pair B (Matéo, ...): outcomes, decision, three slides, review of pair C.
- Pair C (Pierre-Louis, ...): analysis and independent recomputation script, review of pair A, modified case, sources
  of slide 3, this report.

*To complete by the sub-group before Sunday 13/12 23:59: the other members of pairs B and C, and the oral feedback.*

## Next steps

Get a dated paid price (or a measured real spend) for the day model and Cohere to turn the N/A totals into figures;
re-run on more questions to narrow the intervals; give the L3 panel a member outside the gpt-oss family.
