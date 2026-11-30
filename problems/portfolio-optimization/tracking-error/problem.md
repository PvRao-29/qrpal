---
title: Tracking Error and the Information Ratio
difficulty: Easy
order: 4
minutes: 15
tags: tracking error, information ratio, mean-variance
---
A fund is judged against a benchmark. With portfolio weights \(w\) (`weights`) and benchmark weights \(b\)
(`bench`) in the same \(n\) assets, the **active weights** are \(x = w - b\). Given the covariance \(\Sigma\)
(`cov`) and expected returns \(\mu\) (`mu`) of the assets, return the ex-ante **tracking error** (the
volatility of the active return \(x^\top R\)) and the **information ratio** (expected active return divided by
tracking error). Everything is per period; nothing is annualised.

```
tracking_error(weights: list, bench: list, cov: list) -> float
information_ratio(weights: list, bench: list, mu: list, cov: list) -> float
```

- Weights need not sum to 1 (a fund may hold cash or use leverage); `cov` is positive semidefinite and may be
  singular.
- `information_ratio` returns `None` when the active position carries no risk:
  \(x^\top\Sigma x \le 10^{-14}\big(\sum_i |x_i|\sqrt{\Sigma_{ii}}\big)^2\) (this includes \(w = b\)). The tests
  are clear-cut.

### Example
```
cov = [[0.04, 0.018, 0.0], [0.018, 0.0225, 0.0], [0.0, 0.0, 0.01]]
tracking_error([0.5, 0.3, 0.2], [0.4, 0.4, 0.2], cov)                         -> 0.016279
information_ratio([0.5, 0.3, 0.2], [0.4, 0.4, 0.2], [0.08, 0.06, 0.03], cov)  -> 0.122859
```
The active position is \(x = (0.1, -0.1, 0)\): \(x^\top\Sigma x = 0.0004 + 0.000225 - 0.00036 = 0.000265\), and the
expected active return is \(0.008 - 0.006 = 0.002\).

### Follow-up: the best active bet, and the numbers after the fact
**Best active bet.** A manager may take any active position with \(\mathbf 1^\top x = 0\) (fully invested, like
the benchmark) and a tracking error of exactly \(\tau\) (`te_target` \(> 0\)). Return the active weights with
the highest expected active return \(\mu^\top x\). Return `None` when `cov` is not positive definite (Cholesky;
a number you are about to take the square root of at or below \(10^{-10}\) times the largest diagonal entry) or
when `mu` is constant (\(\max\mu - \min\mu < 10^{-12}\)), because every zero-sum bet then has the same expected
return, zero.

```
best_active(mu: list, cov: list, te_target: float) -> list
```

**Realised.** Given the per-period returns of the fund and of the benchmark (same length \(T\)), return the
annualised tracking error and information ratio of the active returns \(d_t\): the sample standard deviation of
\(d\) (divisor \(T - 1\)) times \(\sqrt P\), and the mean of \(d\) over that standard deviation times
\(\sqrt P\), with \(P\) = `periods_per_year`. Return `None` if \(T < 2\) or every \(d_t\) is the same number
(test that on the computed differences themselves; the tests where it matters use exactly representable numbers).

```
realised_tracking(port_returns: list, bench_returns: list, periods_per_year: float) -> list   # [te, ir]
```
```
best_active([0.08, 0.10], [[0.04, 0], [0, 0.09]], 0.05)   -> [-0.138675, 0.138675]
realised_tracking([0.012, -0.004, 0.02, 0.007], [0.01, -0.006, 0.015, 0.009], 252)  -> [0.045596, 9.671890]
```

### Constraints
- \(1 \le n \le 30\) for the ex-ante functions (\(n \le 10\) for `best_active`); \(0 \le T \le 5000\).
- Floats are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)), element by element.

### What the interviewer is probing
- Do you measure risk relative to the benchmark (the variance of \(w - b\)), not as the difference of two
  volatilities?
- Can you solve the best-active-bet problem with two constraints and see what the zero-sum constraint does to
  the expected returns?
- Do you know what IR is good (above 0.5 annualised is respectable), and how the ex-ante and realised numbers
  differ?
