---
title: Walk-Forward Splits and Purged K-Fold
difficulty: Medium
order: 9
minutes: 25
tags: cross-validation, leakage, walk-forward
refs: Palomar, Backtesting Portfolios (Walk-Forward Backtesting; k-Fold Cross-Validation Backtesting; purging and embargo)
---
You have \(n\) observations in time order, indexed \(0, 1, \dots, n-1\). Generate the train/test splits of a
**walk-forward** backtest:

- The first test block starts at index `train` and holds `test` observations. Each later test block starts where
  the previous one ended.
- Only full test blocks are produced. If fewer than `test` observations are left, they are not tested.
- **Rolling** (`anchored = False`): the training window is the `train` observations immediately before the test
  block.
- **Anchored** (`anchored = True`): the training window is everything before the test block, from index 0.

Return one `[train_start, train_end, test_start, test_end]` per split, in time order. All ranges are half-open:
start included, end excluded. Return `[]` if not even one full test block fits.

```
walk_forward(n: int, train: int, test: int, anchored: bool) -> list
```

### Example
```
walk_forward(10, 4, 2, False) -> [[0, 4, 4, 6], [2, 6, 6, 8], [4, 8, 8, 10]]
walk_forward(10, 4, 2, True)  -> [[0, 4, 4, 6], [0, 6, 6, 8], [0, 8, 8, 10]]
walk_forward(11, 4, 3, False) -> [[0, 4, 4, 7], [3, 7, 7, 10]]     # index 10 is left over
```

### Follow-up: purged k-fold with an embargo
K-fold cross-validation tests on every observation once, but in a time series the training data that sits next to
a test block shares information with it. Build the folds so that it does not:

1. **Folds.** Cut \(0, \dots, n-1\) into \(k\) contiguous test blocks, in order. Their sizes differ by at most one:
   the first \(n \bmod k\) folds get \(\lfloor n/k \rfloor + 1\) observations and the rest get \(\lfloor n/k \rfloor\).
2. **Purging.** The label of observation \(i\) is computed from data at times \(i, i+1, \dots, i + \text{horizon}\)
   (think of a forward return over the next `horizon` periods). Two observations *overlap* when their label
   windows share at least one time index, so \(i\) and \(j\) overlap exactly when \(|i - j| \le \text{horizon}\).
   Remove from the training set every observation outside the test block whose label window overlaps the label
   window of **any** test observation. With `horizon = 0` nothing is purged.
3. **Embargo.** On the right-hand side of the test block only, also remove the `embargo` observations that come
   straight after the ones removed in step 2 (straight after the test block itself if step 2 removed nothing
   there). Nothing extra is removed on the left.

Indices that would fall outside \(0, \dots, n-1\) are simply ignored. For each fold, in order, return
`[test_start, test_end, train_indices]`: the half-open test range and the sorted list of training indices that
survive.

```
purged_kfold(n: int, k: int, horizon: int, embargo: int) -> list
```

```
purged_kfold(10, 3, 1, 1) -> [[0, 4, [6, 7, 8, 9]],
                              [4, 7, [0, 1, 2, 9]],
                              [7, 10, [0, 1, 2, 3, 4, 5]]]
```
The fold sizes are 4, 3, 3. In the middle fold the test observations 4, 5, 6 have label windows covering times
4 to 7. Observation 3 (window 3 to 4) and observation 7 (window 7 to 8) overlap them and are purged, observation
8 is embargoed, and 0, 1, 2, 9 remain. In the first fold, 4 is purged and 5 is embargoed.

### Constraints
- `walk_forward`: \(0 \le n \le 10^4\), `train` \(\ge 1\), `test` \(\ge 1\).
- `purged_kfold`: \(2 \le k \le n \le 500\), `horizon` \(\ge 0\), `embargo` \(\ge 0\).
- All outputs are integers and must match exactly.

### What the interviewer is probing
- Can you turn "train on the past, test on the next block" into index arithmetic without an off-by-one?
- Do you see why ordinary k-fold leaks when labels span several periods, on both sides of the test block?
- Do you know the difference between purging (overlapping labels) and an embargo (serial correlation after the
  test block), and what walk-forward gives up compared with k-fold?
