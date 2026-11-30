---
title: Twice the Log Ratio
difficulty: Medium
order: 10
minutes: 25
tags: likelihood ratio, wilks theorem, hypothesis test, p-value, poisson
refs: Bester, Interview Primer, ch. 3.1.6 (Likelihood) and ch. 3.3.1 (Significance tests)
---
You count events in \(k\) groups: group \(i\) has `counts[i]` events in `exposures[i]` units of time, and is modelled as
Poisson with rate \(\lambda_i\) per unit time. Test \(H_0\): all \(\lambda_i\) are equal, against the alternative that
they are unrestricted.

Return the **likelihood ratio statistic** \(2\log\Lambda = 2(\max_{H_1}\log L - \max_{H_0}\log L)\) (natural logs), its
degrees of freedom by **Wilks' theorem**, and the p-value \(P(\chi^2_{df} \ge 2\log\Lambda)\). You will need the
chi-squared upper tail, so implement that too.

```
chi2_sf(x: float, df: int) -> float
poisson_rate_lrt(counts: list, exposures: list) -> list     # [statistic, df, p_value]
```

A group with no events contributes \(0 \cdot \log 0 = 0\). If there are no events at all, the statistic is 0.

### Example
```
chi2_sf(3.841459, 1)                       -> 0.05
chi2_sf(6.0, 2)                            -> 0.0497871      # e^-3
poisson_rate_lrt([20, 10], [1.0, 1.0])     -> [3.3979807, 1, 0.0652763]
poisson_rate_lrt([10, 10], [1.0, 1.0])     -> [0.0, 1, 1.0]
```

### Follow-up: independence in a table
An \(r \times c\) table of counts, each observation classified by row and column. Return the likelihood ratio statistic
(often called \(G\)) for the hypothesis that row and column are independent, its degrees of freedom and its p-value.

```
independence_lrt(table: list) -> list      # [statistic, df, p_value]
```

```
independence_lrt([[10, 20], [30, 60]])      -> [0.0, 1, 1.0]
independence_lrt([[30, 10], [10, 30]])      -> [20.9299258, 1, 4.7639385e-06]
```

### Constraints
- \(2 \le k \le 30\); counts are non-negative integers up to about \(10^{15}\); exposures are positive. Tables are
  up to \(6 \times 6\) with no all-zero row or column. \(1 \le df \le 100\) and \(0 \le x \le 1400\) in `chi2_sf`.
- Some p-values are as small as \(10^{-290}\) and must come back as that number, not 0. Some groups have counts
  near \(10^{15}\) with relative differences of \(10^{-8}\), where the statistic is a small number built from large
  terms.
- p-values are checked to a relative tolerance of \(10^{-9}\); statistics to \(10^{-9}\) relative (absolute
  \(10^{-12}\) for a statistic of zero). Degrees of freedom are integers.

### What the interviewer is probing
- Can you write down the two maximised likelihoods and simplify their ratio?
- Do you know what Wilks' theorem says, how to count the degrees of freedom, and when it fails?
- Can you compute a chi-squared tail far out without it underflowing to zero?
