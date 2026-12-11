# Cross-review by pair B --- TD3

- **Reviewer:** Matéo (pair B).
- **Reviewed:** the tipping point and the 95 % interval of Step 3, as computed by `td3/build_td3.py` (functions
  `total_cost` and `wilson`, printed by `python td3/build_td3.py`), then, once pushed at 15:28, pair C's
  `td3/analysis.md` (TP1, TP2 and the upper-bound table, printed by `python td3/analysis.py`).

## Recomputed

**Tipping point** between line 2 (gpt-oss-120b alone) and line 5 (quorum of the day), the number that moves being x,
the unknown cost per question of the day model calls (`td3/configuration-comparison.csv`, E = 200 USD, A = 2 USD):

```
line 2: 0.00753367 / 20 + 1/20 x 200 + 0/20 x 2 = 0.00037668 + 10 = 10.00037668 USD per question
line 5: 0.01152213 / 20 + x + 0/20 x 200 + 0/20 x 2 = 0.00057611 + x
equal:  x = 10.00037668 - 0.00057611 = 9.99980058 USD per question
```

**Interval** of 0 wrong answers of 20, Wilson, z = 1.96, n = 20, p = 0:

```
centre     = (0 + 3.8416 / 40) / (1 + 3.8416 / 20) = 0.09604 / 1.19208 = 0.08057
half-width = 1.96 x sqrt(0 + 3.8416 / 1600) / 1.19208 = 1.96 x 0.04900 / 1.19208 = 0.08057
interval   = 0 % to 16.1 %
```

## Found

1. The tipping point printed by `build_td3.py` is 9.999800577 USD per question: same value as ours (9.99980058 after
   rounding). The equation uses the figures of the table, the number that moves is named.
2. The interval [0, 0.16113] printed by `build_td3.py` is the same as ours and as the table of the assignment (0 of 20:
   0 % to 16.1 %).
3. `build_td3.py` prints `total at upper: None` for the decision read again at the upper bound: the total of line 5
   is N/A (the day model has no price), so the script gives no figure there. The errors part can still be computed:
   0.16113 x 200 = 32.23 USD per question at the upper bound, against 0.23614 x 200 = 47.23 USD for gpt-oss-120b alone
   at its own upper bound (1 of 20: 23.6 %). The recommendation holds when both lines are read at their upper bounds.

4. Pair C's `td3/analysis.md`, recomputed by hand from `td3/configuration-comparison.csv`:
   - TP1 (line 1 against line 2, E moving): (0.00037668 - 0.00019942) / (2/20) = 0.00017726 / 0.1 = 0.0017726 USD,
     written 0.0018 USD per error: right.
   - TP2 (line 5 against line 2, X moving): 9.99980058 USD per question, written 9.9998: right. Line 4:
     10.00037668 - 0.00143860 - 4/20 x 2 = 9.59893808 USD, written 9.5989: right.
   - Upper bounds: 0 of 20 gives 0.16113 x 200 = 32.23 USD and 1 of 20 gives 0.23614 x 200 = 47.23 USD per question,
     as in the analysis table.
   - `td3/use-case.json` is marked "provisional, to be replaced by td3/decision.md": `td3/decision.md` keeps the same
     use case and the same costs (figure shown to the customer, 200 USD, 2 USD), so no figure of the analysis changes.

## Fixed

- Finding 3 is written with its figures in `td3/decision.md` (section 4) and on slide 3 (`td3/slides.md`); pair C's
  analysis gives the same figures. Our first version wrote 0.236 x 200 = 47.20 USD: corrected to 0.23614 x 200 =
  47.23 USD in `decision.md`, `slides.md` and this file.
- Findings 1, 2 and 4: nothing to fix. Pair C can remove "provisional" from `td3/use-case.json`.
