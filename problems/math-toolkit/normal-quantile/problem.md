---
title: Normal Quantiles to Nine Digits
difficulty: Hard
order: 13
minutes: 40
tags: normal distribution, root finding, numerical methods
refs: Zhou, ch. 3.4 (Newton's method); Zhou, ch. 4.4 (Discrete and Continuous Distributions)
---
Turning a z-score into a probability and back is something a researcher does all day: a t-statistic into a
p-value, a confidence level into a critical value, a tiny p-value from a multiple-testing correction back into "how
many sigmas". The formulas are short. The difficulty is that the interesting cases live in the tails, where
careless floating-point arithmetic silently returns 0, 1 or garbage.

Build the four functions from `math.erf`, `math.erfc`, `math.exp`, `math.log` and `math.sqrt` only. Do not use
`statistics.NormalDist` (its `cdf` returns exactly 0.0 at \(x = -10\) anyway).

**CDF.** \(\Phi(x) = P(Z \le x)\) for a standard normal \(Z\), accurate to a **relative** error of \(10^{-9}\)
everywhere, including far in the lower tail where \(\Phi(x)\) is tiny.

```
normal_cdf(x: float) -> float
```

**Quantile.** The inverse: the \(z\) with \(\Phi(z) = p\). There is no closed form, so solve for it numerically.
The result must be within \(10^{-9}\) (absolute) of the true quantile of the floating-point number `p` you are
given, for every \(p\) from \(10^{-20}\) up to \(1 - 10^{-15}\).

```
normal_quantile(p: float) -> float
```

### Example
```
normal_cdf(0.0)                  -> 0.5
normal_cdf(-1.0)                 -> 0.15865525393145707
normal_cdf(-10.0)                -> 7.6198530241605...e-24    # not 0.0
normal_quantile(0.5)             -> 0.0
normal_quantile(0.975)           -> 1.959963984540054
normal_quantile(1e-12)           -> -7.0344838253011...
normal_quantile(0.999999999999)  -> 7.0344869100478...        # see the note below
```

Note the last two. The float `0.999999999999` is not exactly \(1 - 10^{-12}\): the nearest double is
\(1 - 0.9999779\ldots \times 10^{-12}\), and that difference already moves the answer in the sixth decimal. Your
job is to return the quantile of the number you were actually given, to nine decimals.

### Follow-up: confidence levels
```
two_sided_z(confidence: float) -> float      # the z with P(|Z| <= z) = confidence
prob_within(k: float) -> float               # P(|Z| <= k)
```

`two_sided_z` must be within \(10^{-9}\) (absolute) for confidence levels from \(10^{-6}\) up to \(1 - 10^{-12}\).
`prob_within` must have relative error below \(10^{-9}\) for \(0 \le k \le 40\), including very small \(k\).

```
two_sided_z(0.95)              -> 1.959963984540054
two_sided_z(0.999999999999)    -> 7.1305098928792...
prob_within(2.0)               -> 0.9544997361036416
prob_within(1e-8)              -> 7.978845608028654e-09
```

### Constraints
- \(-37 \le x \le 37\); \(10^{-20} \le p \le 1 - 10^{-15}\); \(10^{-6} \le \text{confidence} \le 1 - 10^{-12}\);
  \(0 \le k \le 40\).
- `normal_cdf` and `prob_within` are checked with a relative tolerance of \(10^{-9}\) and **no** absolute
  tolerance, so a tail probability of \(10^{-24}\) must have nine correct significant digits. `normal_quantile`
  and `two_sided_z` are checked with an absolute tolerance of \(10^{-9}\).
- Speed is not the point: a hundred evaluations of `erfc` per quantile is fine.

### What the interviewer is probing
- Do you know that \(1 + \text{erf}\) and \(\text{erfc}\) are the same on paper and completely different in a tail?
- Can you invert a monotone function robustly, with a bracket or a safeguarded Newton iteration?
- Do you recognise where information is destroyed (\(1 - p\) for \(p\) near 1, \((1 + c)/2\) for \(c\) near 1)
  and restructure the calculation so that the small quantity is never formed by subtraction?
