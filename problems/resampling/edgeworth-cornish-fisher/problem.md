---
title: Edgeworth and Cornish-Fisher for a Skewed Mean
difficulty: Hard
order: 9
minutes: 45
tags: edgeworth expansion, cornish-fisher, skewness, normal approximation
---
Daily P&L is skewed, and a monthly average of 20 days is not yet normal. How wrong is the normal
approximation, and what is the next term?

Let \(x_1, \dots, x_n\) be iid with mean \(\mu\), standard deviation \(\sigma\), skewness \(\gamma = E[(X - \mu)^3]/\sigma^3\)
and **excess** kurtosis \(\kappa = E[(X - \mu)^4]/\sigma^4 - 3\). The standardised mean
\(S_n = \sqrt n(\bar x - \mu)/\sigma\) (true \(\sigma\), not estimated) has mean 0, variance 1, third cumulant \(\gamma/\sqrt n\)
and fourth cumulant \(\kappa/n\), so its characteristic function is

$$E[e^{itS_n}] = e^{-t^2/2}\,\exp\!\Big(\frac{\gamma\,(it)^3}{6\sqrt n} + \frac{\kappa\,(it)^4}{24\,n} + O(n^{-3/2})\Big).$$

Expand the second factor in powers of \(1/\sqrt n\) and invert term by term, using that \((it)^r e^{-t^2/2}\) is the
Fourier transform \(\int e^{itx} f(x)\,dx\) of \(\mathrm{He}_r(x)\varphi(x)\), where \(\varphi\) is the standard normal density
and \(\mathrm{He}_r\) are the (probabilists') Hermite polynomials, \(\mathrm{He}_0 = 1\), \(\mathrm{He}_1 = x\),
\(\mathrm{He}_{r+1} = x\,\mathrm{He}_r - r\,\mathrm{He}_{r-1}\). This gives the **Edgeworth expansion** of
\(P(S_n \le x)\): \(\Phi(x)\) plus a correction of order \(1/\sqrt n\) plus one of order \(1/n\).

Return the expansion truncated after `terms` correction orders: `terms = 0` is \(\Phi(x)\), `1` adds the
\(1/\sqrt n\) term, `2` adds the \(1/n\) term too. Do not clip: far in a tail the truncated expansion can leave
\([0, 1]\); return it as it is.

```
edgeworth_cdf(x: float, n: int, skew: float, exkurt: float, terms: int) -> float
```

Then invert it: the **Cornish-Fisher expansion** of the \(p\)-quantile of \(S_n\) is \(z_p + a_1(z_p)/\sqrt n + a_2(z_p)/n\)
with \(z_p = \Phi^{-1}(p)\) and polynomials \(a_1, a_2\) found by substituting it into the Edgeworth expansion and
matching powers of \(1/\sqrt n\). Return it truncated after `terms` orders in the same way.

```
cornish_fisher_quantile(p: float, n: int, skew: float, exkurt: float, terms: int) -> float
```

### Example
```
edgeworth_cdf(0.0, 10, 2.0, 6.0, 1)               -> 0.5420522     # exponential data, n = 10
edgeworth_cdf(1.0, 20, 2.0, 6.0, 2)               -> 0.8433612
cornish_fisher_quantile(0.975, 10, 2.0, 6.0, 0)   -> 1.9599640
cornish_fisher_quantile(0.975, 10, 2.0, 6.0, 1)   -> 2.2594800
cornish_fisher_quantile(0.975, 10, 2.0, 6.0, 2)   -> 2.2422839
```

### Follow-up: the exact answer for gamma data
If the \(x_i\) are Gamma with shape \(a\) and scale 1 (\(\mu = a\), \(\sigma^2 = a\), skewness \(2/\sqrt a\), excess kurtosis
\(6/a\); \(a = 1\) is the exponential), \(P(S_n \le x)\) has an exact form. Find it and compute it to full precision
(no special-function library: `math.lgamma` is available). Return 0.0 when \(x\) is below the support.

```
gamma_mean_cdf(x: float, n: int, shape: float) -> float
```

```
gamma_mean_cdf(0.0, 10, 1.0)   -> 0.5420703     # the one-term Edgeworth value above was 0.5420522
gamma_mean_cdf(0.5, 1, 1.0)    -> 0.7768698     # 1 - e^(-1.5)
```

### Constraints
- \(|x| \le 6\), \(1 \le n \le 10^6\), `terms` in \(\{0, 1, 2\}\), \(10^{-6} \le p \le 1 - 10^{-6}\), \(|\gamma| \le 3\),
  \(-2 \le \kappa \le 20\).
- `gamma_mean_cdf`: \(0.1 \le\) `shape` \(\le 50\) and \(n \times\) `shape` \(\le 10^4\). Some answers are tail
  probabilities near \(10^{-10}\).
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-14}\)). Use `math.erfc` for \(\Phi\) in the
  lower tail: \(1 + \mathrm{erf}(x)\) loses digits there.

### What the interviewer is probing
- Can you derive the first correction to the CLT, and say which features of the data drive it (skewness at
  order \(1/\sqrt n\), kurtosis and skewness squared at order \(1/n\))?
- Do you know how a skewed mean's quantiles move: the 97.5% quantile of a mean of 10 exponentials is about 2.24
  standard errors, not 1.96?
- Can you compute an exact gamma probability stably, and use it to measure how good each truncation is?
- Do you know where Edgeworth breaks down: far tails, where it can go negative or non-monotone, and small \(n\).
