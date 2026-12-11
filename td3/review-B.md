# Cross-review by pair B --- TD3

- **Reviewer:** Matéo (pair B).
- **Reviewed:** the tipping point and the 95 % interval of Step 3, as computed by `td3/build_td3.py` (functions
  `total_cost` and `wilson`, printed by `python td3/build_td3.py`). At 15:09, pair C's `td3/analysis.md` is not yet in
  `master`: this review must be run again on it once it is pushed.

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
   0.16113 x 200 = 32.23 USD per question at the upper bound, against 0.236 x 200 = 47.20 USD for gpt-oss-120b alone
   at its own upper bound (1 of 20: 23.6 %). The recommendation holds when both lines are read at their upper bounds.

## Fixed

- Finding 3 is written with its figures in `td3/decision.md` (section 4) and on slide 3 (`td3/slides.md`). Pair C should
  use the same figures in `td3/analysis.md` instead of the `None` printed by the script.
- Findings 1 and 2: nothing to fix.
