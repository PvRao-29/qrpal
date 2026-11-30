---
title: Combinatorial Purged Cross-Validation
difficulty: Hard
order: 16
minutes: 35
tags: cross-validation, leakage, combinatorics, backtest paths
refs: Palomar, Backtesting Portfolios (Cross-Validation (CV) backtesting and Purged k-fold CV backtesting name combinatorial purged cross-validation, CPCV, without defining it; the definition used here is the standard one from the reference those slides cite)
---
Walk-forward gives you one backtest path: the one history happened to produce. **Combinatorial purged
cross-validation** (CPCV) gets many paths out of the same data. Cut the timeline into contiguous groups, and
instead of holding out one group at a time, hold out **every combination** of \(k\) groups.

**Groups.** The observations \(0, 1, \dots, n-1\) are cut into `groups` contiguous groups, in order. Sizes differ by
at most one: the first \(n \bmod \text{groups}\) groups have \(\lfloor n/\text{groups} \rfloor + 1\) observations and the
rest have \(\lfloor n/\text{groups} \rfloor\).

**Splits.** Each choice of \(k\) groups is one split: those groups are the test set and the others are the
training set.

**Paths.** A split produces out-of-sample predictions for each of its \(k\) test groups. A *backtest path* is a
full out-of-sample history: one prediction for every group, each taken from some split in which that group was
tested. Predictions are not reused, so the number of complete paths is limited by how many times each group is
tested.

```
n_splits(groups: int, k: int) -> int                  # how many splits there are
n_paths(groups: int, k: int) -> int                   # how many complete backtest paths they can be assembled into
cpcv_splits(n: int, groups: int, k: int) -> list      # the splits themselves
```

`cpcv_splits` returns one `[test_ranges, train_ranges]` per split. The splits are in **lexicographic order** of
their test-group indices: \((0,1), (0,2), \dots, (0,g-1), (1,2), \dots\) for \(k = 2\). Each of `test_ranges` and
`train_ranges` is a list of half-open index ranges `[start, end]` (start included, end excluded), in increasing
order, with **adjacent ranges merged**: test groups `[0, 3)` and `[3, 6)` are reported as the single range
`[0, 6]`.

### Example
```
n_splits(6, 2) -> 15
n_paths(6, 2)  -> 5

cpcv_splits(12, 4, 2) ->
  [[[[0, 6]],            [[6, 12]]],             # test groups 0, 1
   [[[0, 3], [6, 9]],    [[3, 6], [9, 12]]],     # test groups 0, 2
   [[[0, 3], [9, 12]],   [[3, 9]]],              # test groups 0, 3
   [[[3, 9]],            [[0, 3], [9, 12]]],     # test groups 1, 2
   [[[3, 6], [9, 12]],   [[0, 3], [6, 9]]],      # test groups 1, 3
   [[[6, 12]],           [[0, 6]]]]              # test groups 2, 3
```
The four groups are `[0, 3)`, `[3, 6)`, `[6, 9)`, `[9, 12)`.

### Follow-up: purging
The label of observation \(i\) is computed from data at times \(i, i+1, \dots, i + \text{horizon}\), exactly as in the
walk-forward problem of this topic: two observations overlap when their label windows share a time index, so
\(i\) and \(j\) overlap exactly when \(|i - j| \le \text{horizon}\). Remove from each split's training set every
observation that overlaps **any** test observation of that split. There is no embargo here. Report what is left
of the training set in the same format: merged half-open ranges in increasing order, with ranges that have
become empty left out (so `train_ranges` can be `[]`). The test ranges do not change.

```
cpcv_purged(n: int, groups: int, k: int, horizon: int) -> list
```

```
cpcv_purged(12, 4, 2, 1) ->
  [[[[0, 6]],            [[7, 12]]],
   [[[0, 3], [6, 9]],    [[4, 5], [10, 12]]],
   [[[0, 3], [9, 12]],   [[4, 8]]],
   [[[3, 9]],            [[0, 2], [10, 12]]],
   [[[3, 6], [9, 12]],   [[0, 2], [7, 8]]],
   [[[6, 12]],           [[0, 5]]]]
```
In the second split the training block `[3, 6)` has a test block on each side, so it loses index 3 and index 5;
the block `[9, 12)` only has a test block on its left and loses index 9.

### Constraints
- \(1 \le k < \text{groups} \le n \le 10^4\), `horizon` \(\ge 0\). With `horizon = 0`, `cpcv_purged` equals
  `cpcv_splits`.
- In the tests that return splits, the number of splits is at most 5,000. `n_splits` and `n_paths` are called
  with `groups` up to 60 and must return exact integers.
- All outputs are integers and must match exactly.

### What the interviewer is probing
- Can you count how often each group is tested and turn that into the number of paths, with a reason?
- Is your index bookkeeping exact: uneven groups, merged neighbours, the order of the combinations?
- Do you purge on both sides of every test block, and only where a training block actually touches one?
