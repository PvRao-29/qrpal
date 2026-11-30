---
title: Long-Run Variance of an ARMA
difficulty: Medium
order: 3
minutes: 25
tags: long-run variance, spectral density, autocovariance, stationarity
---
The standard error of a long-horizon average is governed not by the variance of one observation but by the
**long-run variance**

$$\Omega = \sum_{k=-\infty}^{\infty}\gamma_k = \gamma_0 + 2\sum_{k\ge1}\gamma_k, \qquad
n\,\mathrm{Var}(\bar x) \to \Omega,$$

where \(\gamma_k = \mathrm{Cov}(x_t, x_{t+k})\). For an ARMA model it has a closed form. Take the ARMA(1,1)

$$x_t = \phi\,x_{t-1} + \varepsilon_t + \theta\,\varepsilon_{t-1},$$

with the \(\varepsilon_t\) uncorrelated, mean 0 and variance \(\sigma^2\), \(|\phi| < 1\), and the process in its
stationary regime. \(\theta\) is any real number (invertibility is not required).

```
arma11_autocov(phi: float, theta: float, sigma: float, lag: int) -> float      # gamma_lag, lag >= 0
arma11_long_run_variance(phi: float, theta: float, sigma: float) -> float     # Omega
```

Both return `None` when \(|\phi| \ge 1\).

### Example
```
arma11_autocov(0.5, 0.0, 1.0, 0)          -> 1.3333333333333333    # AR(1): sigma^2 / (1 - phi^2)
arma11_autocov(0.0, 0.5, 1.0, 1)          -> 0.5                   # MA(1): theta sigma^2
arma11_autocov(0.5, -0.5, 2.0, 0)         -> 4.0                   # the AR and MA factors cancel
arma11_long_run_variance(0.5, 0.0, 1.0)   -> 4.0
arma11_long_run_variance(0.0, 0.5, 1.0)   -> 2.25
arma11_long_run_variance(0.3, -1.0, 2.0)  -> 0.0                   # over-differenced
```

### Follow-up: the frequency view, and any ARMA
**(a)** The spectral density is \(f(\omega) = \frac{1}{2\pi}\sum_{k=-\infty}^{\infty}\gamma_k e^{-ik\omega}\), so that
\(\Omega = 2\pi f(0)\). Return \(f(\omega)\) for the ARMA(1,1), for \(0 \le \omega \le \pi\).

```
arma11_spectral_density(phi: float, theta: float, sigma: float, omega: float) -> float
```

```
arma11_spectral_density(0.0, 0.0, 1.0, 1.3)       -> 0.15915494309189535   # 1 / (2 pi) at every frequency
arma11_spectral_density(0.5, 0.0, 1.0, 0.0)       -> 0.6366197723675814    # Omega / (2 pi)
arma11_spectral_density(0.0, 0.5, 1.0, math.pi)   -> 0.039788735772973836  # 0.25 / (2 pi)
```

**(b)** Return \(\Omega\) for a general ARMA(\(p, q\)),

$$x_t = \phi_1 x_{t-1} + \dots + \phi_p x_{t-p} + \varepsilon_t + \theta_1\varepsilon_{t-1} + \dots + \theta_q\varepsilon_{t-q},$$

given `phis` \(= [\phi_1, \dots, \phi_p]\) and `thetas` \(= [\theta_1, \dots, \theta_q]\) (either may be empty). Return
`None` if the AR part is **not stationary**: if \(1 - \phi_1 z - \dots - \phi_p z^p\) has a root with
\(|z| \le 1\), even when an MA root would cancel it. Checking each \(|\phi_j| < 1\) is not the test.

```
arma_long_run_variance(phis: list, thetas: list, sigma: float) -> float
```

```
arma_long_run_variance([0.5], [0.5], 1.0)        -> 9.0
arma_long_run_variance([0.5, 0.3], [0.4], 1.0)   -> 49.0
arma_long_run_variance([0.5, 0.5], [], 1.0)      -> None     # a unit root
arma_long_run_variance([1.2, -0.5], [], 1.0)     -> 11.11111111111111    # stationary although phi_1 > 1
```

### Constraints
- \(|\phi| < 1\) apart from the `None` cases, \(1 - |\phi| \ge 10^{-7}\); \(|\theta| \le 2\); \(\sigma > 0\); \(0 \le\)
  `lag` \(\le 1000\).
- **Tested regimes:** \(\phi\) within \(10^{-6}\) of \(1\) at \(\omega = 10^{-4}\), \(\phi\) within \(10^{-7}\) of \(-1\) at
  \(\omega\) within \(10^{-5}\) of \(\pi\), and \(\theta\) within \(10^{-8}\) of \(-1\) at low frequency. There the
  textbook form \(1 - 2\phi\cos\omega + \phi^2\) loses most of its digits.
- (b): \(p, q \le 4\); stationary test cases have every root at \(|z| > 1.1\), non-stationary ones have a root
  at \(|z| \le 0.85\) or exactly at \(z = \pm 1\).
- Checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\) for answers that are 0).

### What the interviewer is probing
- Can you get ARMA autocovariances from the moment equations, and see that beyond lag 1 only the AR part acts?
- Do you know \(\Omega = \sigma^2\,\theta(1)^2/\phi(1)^2\): the lag polynomials evaluated at 1, i.e. the spectral
  density at frequency zero?
- Can you tell when an AR polynomial is stationary without a root finder, and keep a spectral density accurate
  near a unit root?
