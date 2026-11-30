---
title: Log-Sum-Exp and the Softmax
difficulty: Easy
order: 2
minutes: 10
tags: floating point, log-sum-exp, overflow
---
Likelihoods are products of many small numbers, so you work with their logarithms. Then, sooner or later, you have
to **add** two likelihoods that you only hold as logs: the evidence of a mixture model, the normaliser of a softmax
over signal scores, a posterior over a grid of parameters. With log-likelihoods of \(-1000\), `math.exp` returns 0
for every term and the log of the sum is `log(0)`; with scores of \(+1000\) it overflows.

Write the log of a sum of exponentials, and the softmax, so that they work for any finite inputs:

$$\text{logsumexp}(x) = \ln \sum_{i} e^{x_i}, \qquad \text{softmax}(x)_i = \frac{e^{x_i}}{\sum_j e^{x_j}}.$$

```
logsumexp(xs: list) -> float      # None for an empty list
softmax(xs: list) -> list         # [] for an empty list
```

### Example
```
logsumexp([0.0, 0.0])            -> 0.6931471805599453      # ln 2
logsumexp([1000.0, 1000.0])      -> 1000.6931471805599     # exp(1000) overflows
logsumexp([-1000.0, -1000.0])    -> -999.3068528194401     # exp(-1000) underflows to 0
logsumexp([])                    -> None
softmax([0.0, 1.0986122886681098])   -> [0.25, 0.75]          # ln 3
softmax([-800.0, -1500.0])       -> [1.0, 9.85967654375977e-305]
```

### Follow-up: subtracting in log space
Given \(a > b\), return \(\ln(e^a - e^b)\), accurate to a relative \(10^{-12}\) (with an absolute \(10^{-14}\)) for
any gap \(a - b > 0\), from \(10^{-12}\) to 1000. Return `None` if \(a \le b\).

```
log_sub_exp(a: float, b: float) -> float
```

```
log_sub_exp(0.0, -0.6931471805599453)   -> -0.6931471805599453   # ln(1 - 1/2)
log_sub_exp(1000.0, 999.0)              -> 999.5413248546129
log_sub_exp(0.0, -40.0)                 -> -4.248354255291589e-18
log_sub_exp(1.0, 1.0)                   -> None
```

### Constraints
- Up to 1000 entries, each with \(|x_i| \le 1000\).
- `logsumexp` is checked with a relative tolerance of \(10^{-12}\) (absolute \(10^{-14}\)). `softmax` is checked
  entry by entry with a relative tolerance of \(10^{-11}\) and **no** absolute tolerance: a probability of
  \(10^{-300}\) must be right in its leading digits, not just "about zero". Hidden tests never include an entry
  so small that it underflows (below \(e^{-745}\) times the largest) except by a wide margin.
- Use `math.exp`, `math.log`, `math.log1p` and `math.expm1` as you like.

### What the interviewer is probing
- Do you know the shift-by-the-maximum identity, and why it removes both overflow and underflow?
- Can you say which terms can still underflow after the shift, and why that is harmless?
- For the subtraction, do you notice that a second cancellation appears when \(a - b\) is tiny, and which of
  `log1p` and `expm1` rescues each regime?
