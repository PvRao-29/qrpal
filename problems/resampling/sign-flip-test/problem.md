---
title: Exact Sign-Flip Test
difficulty: Medium
order: 7
minutes: 25
tags: sign-flip test, permutation test, p-value, dynamic programming
---
You ran two versions of an execution algorithm on the same 30 days, alternating which one traded each order,
and recorded each day's **difference** in slippage, `diffs[i]` = cost of B minus cost of A, in basis points.
If A is no better than B, there is a natural null hypothesis that needs no distributional assumption: each
day's difference is **symmetric about zero**, independently across days. Then, given the magnitudes
\(|d_1|, \dots, |d_n|\), every one of the \(2^n\) sign patterns was equally likely, and the observed signs are one
of them.

Return the **exact one-sided p-value** for "A is better" (positive differences): the fraction of the \(2^n\)
patterns \(s \in \{-1, +1\}^n\) for which \(\sum_i s_i |d_i| \ge \sum_i d_i\). Ties count, and so does the observed
pattern itself.

```
sign_flip_p_value(diffs: list) -> float
```

### Example
```
sign_flip_p_value([1.5, -0.5, 2.0, 0.25])  -> 0.1875
sign_flip_p_value([2.5])                    -> 0.5
sign_flip_p_value([1, 1, -1, -1])           -> 0.6875
```
In the first call the observed sum is 3.25. Of the 16 patterns only three reach it: the observed one, all four
signs positive (4.25), and only 0.25 negative (3.75). So the p-value is \(3/16\).

### The catch
With 30 days there are about \(10^9\) patterns, too many to list. Every difference has at most two decimals;
in whole hundredths, the magnitudes are integers.

### Follow-up: two-sided, and ranks
**(a)** Return the fraction of patterns with \(\big|\sum_i s_i|d_i|\big| \ge \big|\sum_i d_i\big|\).

```
sign_flip_p_value_two_sided(diffs: list) -> float
```

```
sign_flip_p_value_two_sided([1.5, -0.5, 2.0, 0.25])  -> 0.375
sign_flip_p_value_two_sided([1, 1, -1, -1])           -> 1.0
```

**(b)** The **signed-rank** version replaces magnitudes by their ranks, so one wild day cannot dominate. Drop the
zero differences; rank the remaining \(m\) magnitudes from 1 (smallest) to \(m\), giving tied magnitudes the
average of the ranks they span; let \(W^+\) be the sum of the ranks of the positive differences. Return the
fraction of the \(2^m\) sign patterns of the nonzero differences whose \(W^+\) is at least the observed one (1.0 if
every difference is zero).

```
signed_rank_p_value(diffs: list) -> float
```

```
signed_rank_p_value([1.5, -0.5, 2.0, 0.25])  -> 0.1875    # ranks 3, 2, 4, 1; W+ = 8
signed_rank_p_value([0, 0, 1.0])              -> 0.5
```

### Constraints
- \(1 \le n \le 30\); every value is a multiple of 0.01 (given as a float, so convert with `round(100 * d)`) with
  \(|d| \le 50\). Some are exactly zero.
- Answers are checked to a **relative** tolerance of \(10^{-9}\) with no absolute allowance; some p-values are as
  small as \(2^{-30} \approx 9.3 \times 10^{-10}\). Count with exact integers and divide once.

### What the interviewer is probing
- Can you state the null that justifies flipping signs (symmetry, not just a zero mean), and why it needs no
  normality?
- Do you turn "sum at least as large" into a statement about the subset of flipped days, and count subsets by
  their sum instead of listing them?
- Do you know why zeros do not matter here, and what the rank version gives up and gains?
- How does this differ from shuffling labels between two independent samples?
