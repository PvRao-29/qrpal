---
title: False Discoveries
difficulty: Medium
order: 12
minutes: 25
tags: multiple testing, p-value, false discovery rate, significance
refs: Palomar, Backtesting Portfolios (Backtesting and Its Dangers: multiple testing and backtest overfitting); Max Dama on Automated Trading, §6.2 (Multiple Strategies: spurious correlation)
---
You screen \(m\) candidate signals and get one p-value for each: the probability, if that signal were
worthless, of a backtest at least as good as the one you saw. At 5% a worthless signal passes one time in
twenty, so a screen of several hundred is guaranteed to "find" something. Implement the two standard
corrections. Both return the **indices** (positions in the input list, starting at 0) of the hypotheses they
reject, **in increasing order**; an empty input returns `[]`.

**Bonferroni** keeps the chance of *even one* false positive at or below \(\alpha\): reject hypothesis \(i\)
when \(p_i \le \alpha/m\).

**Benjamini-Hochberg (BH)** keeps the *expected share of false positives among the rejections* (the false
discovery rate) at or below \(q\):

1. Sort the p-values in increasing order, \(p_{(1)} \le p_{(2)} \le \dots \le p_{(m)}\).
2. Find the **largest** rank \(k\) with \(p_{(k)} \le \frac{k}{m}\,q\). If no rank qualifies, reject nothing.
3. Reject **every** hypothesis whose p-value is at most \(p_{(k)}\). That is the \(k\) smallest p-values, and
   it includes any that sit above their own line \(\frac{j}{m}q\). Tied p-values are always rejected or kept
   together.

```
bonferroni(pvalues: list, alpha: float) -> list
benjamini_hochberg(pvalues: list, q: float) -> list
```

### Example
```
p = [0.028, 0.5, 0.005, 0.045, 0.024]
bonferroni(p, 0.05)         -> [2]            # only 0.005 is below 0.05 / 5 = 0.01
benjamini_hochberg(p, 0.05) -> [0, 2, 4]
```

Sorted, the p-values are 0.005, 0.024, 0.028, 0.045, 0.5 and the lines \(\frac{k}{5}\,0.05\) are 0.01, 0.02,
0.03, 0.04, 0.05. Rank 1 passes, rank 2 fails (0.024 > 0.02), rank 3 passes (0.028 ≤ 0.03), ranks 4 and 5
fail. The largest passing rank is 3, so the three smallest are rejected, **including 0.024**, which failed
its own line.

### Follow-up: adjusted p-values
Rerunning the procedure for every \(q\) someone might ask about is clumsy. Instead report, for each
hypothesis, the **smallest \(q\) at which `benjamini_hochberg` would reject it** (its BH-adjusted p-value), in
the same order as the input. Then the hypotheses rejected at any level \(q\) are exactly those whose adjusted
value is at most \(q\).

```
bh_adjusted(pvalues: list) -> list
```

```
bh_adjusted([0.028, 0.5, 0.005, 0.045, 0.024]) -> [0.0466667, 0.5, 0.025, 0.05625, 0.0466667]
```

Here 0.024 on its own would need \(q = 5 \times 0.024 / 2 = 0.06\), but it is already rejected at
\(q = 5 \times 0.028/3 = 0.0467\), when rank 3 passes and takes rank 2 with it.

### Constraints
- \(0 \le m \le 2000\), every p-value is in \([0, 1]\), and \(0 < \alpha, q < 1\). Ties among the p-values
  are allowed.
- In the tests no p-value lies within a relative \(10^{-9}\) of \(\alpha/m\) or of any line \(\frac{k}{m}q\), so
  floating-point rounding (or \(\le\) against \(<\)) never decides a rejection.
- Index lists must match exactly. Adjusted values are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you know what each procedure controls, and why the first works under any dependence between the tests?
- Do you implement "the largest rank that passes" and not "stop at the first rank that fails"?
- Can you explain where the line \(\frac{k}{m}q\) comes from, and why the adjusted values need a running
  minimum?
