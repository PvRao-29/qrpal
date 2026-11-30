---
title: Heston by Fourier Inversion
difficulty: Hard
order: 25
minutes: 60
tags: fourier pricing, characteristic function, stochastic volatility
---
In the Heston model the variance is itself random and mean-reverting, which produces a smile, and yet the
characteristic function of \(\ln S_T\) is known in closed form. Prices then come from one-dimensional Fourier
integrals. The famous difficulty is not the formula but the complex logarithm in it: written the original way it
jumps branches for long maturities and the price is silently wrong. Use the form below, which does not.

**Model.** \(dS_t = (r - q)S_t\,dt + \sqrt{v_t}\,S_t\,dW_t\), \(dv_t = \kappa(\theta - v_t)\,dt + \sigma\sqrt{v_t}\,dZ_t\),
\(d\langle W, Z\rangle_t = \rho\,dt\), with \(v_0\) the current variance.

**Characteristic function** \(\varphi(u) = E[e^{iu\ln S_T}]\): with \(b = \kappa - i\rho\sigma u\),
\(d = \sqrt{b^2 + \sigma^2(u^2 + iu)}\) (principal square root), \(g = (b - d)/(b + d)\),

$$\varphi(u) = \exp\Big(iu(\ln S + (r - q)T) + \frac{\kappa\theta}{\sigma^2}\Big[(b - d)T - 2\ln\frac{1 - ge^{-dT}}{1 - g}\Big]
+ \frac{v_0}{\sigma^2}(b - d)\frac{1 - e^{-dT}}{1 - ge^{-dT}}\Big)$$

with the principal logarithm. The same expression is used for complex \(u\).

**Price.** \(C = Se^{-qT}P_1 - Ke^{-rT}P_2\) with

$$P_2 = \frac12 + \frac1\pi\int_0^\infty \operatorname{Re}\Big[\frac{e^{-iu\ln K}\varphi(u)}{iu}\Big]du,\qquad
P_1 = \frac12 + \frac1\pi\int_0^\infty \operatorname{Re}\Big[\frac{e^{-iu\ln K}\varphi(u - i)}{iu\,\varphi(-i)}\Big]du,$$

where \(\varphi(-i) = Se^{(r-q)T}\). Evaluate the integrals numerically, accurate to about \(10^{-8}\) of the price.

```
heston_call(S, K, T, r, q, v0, kappa, theta, sigma, rho) -> float
```

### Example
```
heston_call(100, 100, 1, 0.05, 0, 0.04, 2.0, 0.04, 0.3, -0.7)   -> 10.39421856...
heston_call(100, 100, 1, 0.05, 0, 0.04, 2.0, 0.04, 1e-4, 0.0)   -> 10.45058355...   # almost Black-Scholes at 20% (10.4505836)
heston_call(100, 100, 10, 0.0, 0, 0.04, 0.5, 0.04, 1.0, -0.9)   -> 13.08467013...
```

### Part 2: the characteristic function
```
heston_cf(u, S, T, r, q, v0, kappa, theta, sigma, rho) -> list    # [Re, Im] of phi(u) for real u
```

### Follow-up: puts
```
heston_put(S, K, T, r, q, v0, kappa, theta, sigma, rho) -> float
```

### Constraints
- \(1 \le S \le 10^4\), \(0.5 \le K/S \le 2\), \(0.05 \le T \le 30\), \(0 \le r, q \le 0.1\); \(0.005 \le v_0, \theta \le 0.3\),
  \(0.2 \le \kappa \le 5\), \(10^{-4} \le \sigma \le 1.5\), \(-0.95 \le \rho \le 0.5\); \(0 \le u \le 50\).
- Prices are compared with a relative tolerance of \(10^{-7}\) and an absolute tolerance of \(10^{-8}\); the
  characteristic function with \(10^{-9}\) and \(10^{-12}\). The reference takes a few milliseconds per price.
- \(\sigma\) goes down to \(10^{-4}\), where \(b - d\) and the logarithm are both \(O(\sigma^2)\) and are then divided by
  \(\sigma^2\): compute them without cancellation (\(b - d = -\sigma^2(u^2 + iu)/(b + d)\), and \(\ln(1 + z)\) for small \(z\)).

### What the interviewer is probing
- Do you know why the price is an integral of the characteristic function (Gil-Pelaez inversion, the two
  probabilities under two measures), and where \(\varphi(u - i)/\varphi(-i)\) comes from?
- Do you know the branch-cut problem of the complex logarithm and why this form of \(\varphi\) avoids it?
- Can you integrate an oscillating, slowly or quickly decaying integrand to a stated accuracy, and check it?
