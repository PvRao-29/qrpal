---
title: Exact Binomial Test
difficulty: Medium
order: 6
minutes: 20
tags: hypothesis test, p-value, binomial, normal approximation
refs: Bester, Interview Primer, question 10; MIT Quant Bible, §3.1 (LLN and CLT)
---
You run \(n\) independent trials and see \(k\) successes. The null hypothesis says each trial succeeds with
probability \(p_0\). How surprising is the result?

Return the **exact two-sided p-value**, defined here as the total probability, under the null, of every
outcome that is *no more likely than the one observed*:

$$\text{p-value} = \sum_{j \,:\, P(X = j) \,\le\, P(X = k)} P(X = j), \qquad X \sim \text{Binomial}(n, p_0).$$

The observed outcome itself is always included. Outcomes whose probability equals that of \(k\) must be
included too, so compare with a small relative slack: count \(j\) when
\(P(X = j) \le P(X = k)\,(1 + 10^{-7})\).

```
p_value(n: int, k: int, p0: float) -> float
```

### Example
```
p_value(10, 5, 0.5)   -> 1.0          # nothing is more likely than 5 of 10
p_value(100, 60, 0.5) -> 0.0568879    # 60 heads in 100 flips of a fair coin
p_value(10, 3, 0.2)   -> 0.4295747    # the null is skewed, so the two tails are not mirror images
```

### Follow-up: the normal approximation
Approximate the count by a normal distribution with the null's mean and variance, form the z-score of the
observed count, and return the two-sided tail probability \(P(|Z| \ge |z|)\). Do **not** apply a continuity
correction.

```
z_test_p_value(n: int, k: int, p0: float) -> float
```

```
z_test_p_value(100, 60, 0.5) -> 0.0455003
```

### Constraints
- \(1 \le n \le 500\), \(0 \le k \le n\), \(0 < p_0 < 1\).
- Answers are checked to a relative tolerance of \(10^{-9}\). In the tests no outcome's probability falls
  within one part in \(10^{4}\) of the observed outcome's unless the two are exactly equal, so the slack
  above only ever catches true ties.
- Some exact p-values are tiny (down to about \(10^{-298}\), still an ordinary double). They must come back as
  that number, not as 0: watch for intermediate results that underflow even when the answer does not.
- In the z-test follow-up the z-scores are at most 4 in absolute value.

### What the interviewer is probing
- Can you state what a p-value is, precisely, before computing one?
- Do you know what "two-sided" should mean when the null distribution is not symmetric?
- Can you explain why the exact answer for 60 heads in 100 is above 5% while the z-test says it is below, and
  what a continuity correction would do about it?
