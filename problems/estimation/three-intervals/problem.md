---
title: Three Ways to an Interval
difficulty: Medium
order: 11
minutes: 25
tags: confidence interval, score test, likelihood ratio, binomial, numerical stability
refs: MIT Quant Bible, §3.2 (Confidence Intervals)
---
You see \(k\) successes in \(n\) independent trials and want a confidence interval for the success probability
\(p\), with \(\hat p = k/n\) and a normal quantile \(z\) (1.96 for 95%). There are three standard ways to build one,
each the set of \(p\) that a different asymptotic test does not reject.

1. **Wald**: \(\hat p \pm z\sqrt{\hat p(1 - \hat p)/n}\). Do not clip it to \([0, 1]\).
2. **Score** (Wilson): every \(p \in [0, 1]\) with \(|\hat p - p| \le z\sqrt{p(1-p)/n}\), the standard error
   evaluated at the candidate \(p\) rather than at \(\hat p\).

Return each as `[lo, hi]`.

```
wald_interval(k: int, n: int, z: float) -> list
score_interval(k: int, n: int, z: float) -> list
```

### Example
```
wald_interval(5, 10, 2.0)    -> [0.1837722, 0.8162278]
wald_interval(0, 10, 1.96)   -> [0.0, 0.0]
score_interval(5, 10, 2.0)   -> [0.2327388, 0.7672612]
score_interval(0, 10, 2.0)   -> [0.0, 0.2857143]
```

### Follow-up: the likelihood ratio interval
3. **Likelihood ratio**: every \(p \in [0, 1]\) with \(2\big[\ell(\hat p) - \ell(p)\big] \le z^2\), where
   \(\ell(p) = k\log p + (n - k)\log(1 - p)\) is the binomial log-likelihood (with \(0\log 0 = 0\), so that \(\ell(\hat p)\) is
   finite at \(k = 0\) and \(k = n\)).

```
lr_interval(k: int, n: int, z: float) -> list
```

```
lr_interval(5, 10, 2.0)    -> [0.2129112, 0.7870888]
lr_interval(0, 10, 2.0)    -> [0.0, 0.1812692]      # 1 - e^-0.2
```

### Constraints
- \(1 \le n \le 10^{12}\), \(0 \le k \le n\), \(0.5 \le z \le 5\).
- Some tests have one success in a trillion trials: interval ends near \(10^{-14}\) or \(10^{-18}\), which must be
  right to the relative tolerance, as must ends within \(10^{-13}\) of 1.
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you know that an interval is an inverted test, and which test each of these inverts?
- Can you say why Wald fails at \(k = 0\) and near the edges, and what the other two do instead?
- Can you solve the score quadratic and the likelihood equation without losing a tiny root to cancellation?
