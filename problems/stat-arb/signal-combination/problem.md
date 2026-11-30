---
title: Combining Signals
difficulty: Medium
order: 12
minutes: 20
tags: signal combination, signal evaluation, correlation
---
You have \(K\) signals, each standardised to unit variance. Signal \(i\) has information coefficient \(\mathrm{IC}_i\), its
correlation with the next period's return, and the signals have correlation matrix \(S\) with each other. A combined
signal \(c = \sum_i w_i s_i\) has its own IC, \(\mathrm{corr}(c, r)\). Assume everything is stationary and these
population correlations are known exactly.

```
combined_ic(ics: list, corr: list) -> float        # the largest IC any linear combination can reach
combo_weights(ics: list, corr: list) -> list       # weights that reach it, scaled so Var(c) = 1
equal_weight_ic(ics: list, corr: list) -> float    # IC of s_1 + ... + s_K
```

Return `None` when the answer is undefined:
- \(S\) is singular (one signal is an exact combination of others);
- the inputs are impossible: no correlation matrix of \((r, s_1, \dots, s_K)\) has these entries;
- `combo_weights` when every IC is zero (no direction is best);
- `equal_weight_ic` when the sum of the signals has zero variance.

### Example
```
ics  = [0.04, 0.03, 0.02]
corr = [[1, 0.5, 0.2], [0.5, 1, 0.3], [0.2, 0.3, 1]]
combined_ic(ics, corr)        -> 0.0427716233583188
combo_weights(ics, corr)      -> [0.7632878123429884, 0.24755280400313123, 0.2406763372252666]
equal_weight_ic(ics, corr)    -> 0.04024922359499621

combined_ic([0.05, 0.0], [[1, 0.6], [0.6, 1]])     -> 0.0625
combo_weights([0.05, 0.0], [[1, 0.6], [0.6, 1]])   -> [1.25, -0.75]
```

The second signal predicts nothing on its own, yet it raises the IC from 0.05 to 0.0625: shorting it removes noise
that it shares with the first.

### Constraints
- \(1 \le K \le 8\); `corr` is symmetric with ones on the diagonal; entries have at most 4 decimals.
- Every non-singular \(S\) in the tests is comfortably positive definite. A singular one is exactly singular.
- Checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you write the IC of a combination as \(w^\top\mathrm{IC}/\sqrt{w^\top Sw}\) and maximise it (Cauchy-Schwarz, or a
  regression of the return on the signals)?
- Do you know that correlated signals add less than their ICs suggest, and that a zero-IC signal can still help?
- Can you tell when a set of ICs and correlations is impossible?
