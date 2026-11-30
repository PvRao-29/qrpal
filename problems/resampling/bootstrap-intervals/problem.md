---
title: Three Intervals from One Set of Resamples
difficulty: Medium
order: 6
minutes: 25
tags: bootstrap, confidence interval, jackknife, quantiles
---
You have a sample `xs` of \(n\) values, a statistic \(T\), and \(B\) bootstrap resamples already drawn for you:
`resamples[b]` is a list of \(n\) indices into `xs` (with repeats). Let \(\hat\theta = T(\text{xs})\) and
\(\theta^*_b = T(\text{xs}[\text{resamples}[b]])\). Build three two-sided intervals of nominal coverage `level`
\(= 1 - \alpha\) from the same \(\theta^*_b\).

**Statistics.** `"mean"` is the sample mean; `"sd"` is the sample standard deviation with the \(n - 1\) divisor
(for the data and for every resample alike).

**Quantiles.** \(Q(q)\), for \(0 \le q \le 1\), is the linearly interpolated quantile of the \(B\) values: sort them as
\(v_0 \le \dots \le v_{B-1}\), let \(h = (B-1)q\) and \(j = \lfloor h\rfloor\), and return \(v_j + (h - j)(v_{j+1} - v_j)\) (just
\(v_{B-1}\) when \(j = B - 1\)).

1. **Percentile**: \([\,Q(\alpha/2),\ Q(1 - \alpha/2)\,]\).
2. **Basic**: use the bootstrap distribution of \(\theta^* - \hat\theta\) as a stand-in for that of \(\hat\theta - \theta\), and
   solve for \(\theta\). Derive the endpoints yourself; they are again built from \(Q(\alpha/2)\), \(Q(1 - \alpha/2)\) and
   \(\hat\theta\).

```
percentile_interval(xs: list, resamples: list, stat: str, level: float) -> list
basic_interval(xs: list, resamples: list, stat: str, level: float) -> list
```

### Example
```
xs = [1, 2, 3, 4, 10]
resamples = [[1, 4, 4, 1, 2], [4, 3, 4, 0, 4], [0, 3, 2, 4, 1], [1, 3, 4, 4, 3], [3, 1, 1, 1, 4],
             [3, 0, 0, 1, 4], [0, 2, 0, 2, 3], [4, 3, 3, 3, 4], [3, 1, 2, 0, 0], [1, 3, 1, 2, 3]]
percentile_interval(xs, resamples, "mean", 0.8)  -> [2.38, 6.46]
basic_interval(xs, resamples, "mean", 0.8)       -> [1.54, 5.62]
```
The ten resample means, sorted, are 2.2, 2.4, 3.0, 3.6, 4.0, 4.0, 5.4, 6.0, 6.4, 7.0. \(Q(0.1)\) sits at position
0.9, so it is \(2.2 + 0.9 \times 0.2 = 2.38\).

### Follow-up: BCa
The bias-corrected and accelerated interval reads the bootstrap distribution at adjusted levels. With \(\Phi\)
the standard normal distribution function:

- **bias correction** \(z_0 = \Phi^{-1}(p_0)\), where \(p_0\) is the fraction of the \(\theta^*_b\) **strictly** below \(\hat\theta\);
- **acceleration** from the jackknife: with \(\hat\theta_{(i)}\) the statistic of `xs` without its \(i\)-th value,
  \(\bar\theta_{(\cdot)}\) their mean and \(d_i = \bar\theta_{(\cdot)} - \hat\theta_{(i)}\),
  \(a = \dfrac{\sum_i d_i^3}{6\,\big(\sum_i d_i^2\big)^{3/2}}\) (take \(a = 0\) if every \(d_i\) is 0);
- for \(z_j = \Phi^{-1}(\alpha/2)\) and \(\Phi^{-1}(1 - \alpha/2)\): \(\alpha_j = \Phi\!\Big(z_0 + \dfrac{z_0 + z_j}{1 - a(z_0 + z_j)}\Big)\), and the interval is
  \([\,Q(\alpha_1),\ Q(\alpha_2)\,]\).

Return `None` when the interval is undefined: \(p_0\) is 0 or 1, or some \(1 - a(z_0 + z_j) \le 0\).

```
bca_interval(xs: list, resamples: list, stat: str, level: float) -> list
```

```
bca_interval(xs, resamples, "mean", 0.8)  -> [2.2963881, 6.1113426]
```
(Here \(p_0 = 0.4\): the two resamples whose mean is exactly 4 are not below \(\hat\theta = 4\).)

### Constraints
- \(2 \le n \le 40\), \(1 \le B \le 1000\), \(0 <\) `level` \(< 1\).
- Apart from the worked example (whose data are integers, so its means are exact), no \(\theta^*_b\) in the tests is
  within \(10^{-9}\) of \(\hat\theta\): the count in \(p_0\) never depends on rounding.
- You need \(\Phi^{-1}\) to about 12 digits: `math.erf` and `math.erfc` are available, and bisection or Newton's
  method on them is enough.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Do you know the three intervals and the assumption behind each (the percentile interval is right if some
  transform of \(\hat\theta\) is symmetric about \(\theta\); the basic interval if \(\hat\theta - \theta\) is pivotal)?
- Can you derive the basic interval and see that it is the percentile interval reflected about \(\hat\theta\), which
  is why the two disagree most for skewed statistics?
- Can you explain what \(z_0\) and \(a\) correct, and why BCa is second-order accurate while the other two are only
  first-order?
