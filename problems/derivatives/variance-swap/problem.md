---
title: Variance Swaps from a Strip of Options
difficulty: Medium
order: 15
minutes: 25
tags: variance swap, static replication, implied volatility
---
A variance swap pays the realised variance of returns minus a strike fixed today. Its fair strike needs no model
of volatility at all: a delta-hedged **log contract** earns exactly the realised variance, and a log contract is a
static strip of out-of-the-money options weighted by \(1/K^2\). So the fair variance is a weighted sum of today's
option prices, the idea behind the VIX.

**The rule.** You get strikes \(K_0 < \dots < K_{n-1}\) with a put and a call price at each, all expiring at \(T\), the
forward \(F\) to \(T\), and the continuously compounded rate \(r\). Let \(K_*\) be the largest strike \(\le F\). Use

- \(Q_i\) = the put price if \(K_i < K_*\), the call price if \(K_i > K_*\), and the average of the put and call at \(K_*\);
- \(\Delta K_i = (K_{i+1} - K_{i-1})/2\) inside the grid, \(\Delta K_0 = K_1 - K_0\), \(\Delta K_{n-1} = K_{n-1} - K_{n-2}\);

and return the annualised fair variance

$$\sigma^2_{fair} = \frac{2e^{rT}}{T}\sum_{i=0}^{n-1}\frac{\Delta K_i}{K_i^2}\,Q_i \;-\; \frac{1}{T}\Big(\frac{F}{K_*} - 1\Big)^2.$$

```
var_swap_strike(strikes: list, puts: list, calls: list, F: float, r: float, T: float) -> float
```

### Example
```
var_swap_strike([90, 100, 110], [1.0, 4.0, 11.0], [11.0, 4.0, 1.0], 100, 0, 1)    -> 0.01212202...
```
Here \(K_* = 100\), the strip is the put at 90, the straddle average at 100 and the call at 110, and the correction is 0.

### Part 2: the P&L of a variance swap
Variance swaps are quoted in vol but settled in variance. With **vega notional** \(N_{vega}\), the variance notional is
\(N_{vega}/(2\sqrt{K_{var}})\) and the payoff is \(\dfrac{N_{vega}}{2\sqrt{K_{var}}}\big(\sigma_R^2 - K_{var}\big)\), where the realised
variance from closing prices \(S_0, \dots, S_m\) is \(\sigma_R^2 = \dfrac{A}{m}\sum_{j=1}^{m}\big(\ln(S_j/S_{j-1})\big)^2\) (no mean
subtracted, \(A\) periods per year).

```
var_swap_pnl(path: list, k_var: float, vega_notional: float, periods_per_year: float) -> float
```
```
var_swap_pnl([100, 101, 100], 0.04, 1e5, 252)  -> -3762.4277...     # two 1% moves: realised variance 0.025 vs a 0.04 strike
```

### Constraints
- \(3 \le n \le 500\), strikes in \([1, 10^4]\), at least one strike \(\le F\) and one \(> F\); \(|r| \le 0.1\),
  \(0.01 \le T \le 5\). Path lengths up to 1000, \(0 < K_{var} \le 4\).
- Answers are compared with a relative tolerance of \(10^{-9}\) and an absolute tolerance of \(10^{-12}\).

### What the interviewer is probing
- Do you know why a log contract replicates variance (Itô: \(d\ln S = dS/S - \tfrac12\sigma^2dt\)) and why its strip has
  weights \(1/K^2\)?
- Do you see what the discrete rule approximates and where its errors come from (strike spacing, truncation of the
  wings, \(K_*\) not equal to \(F\))?
- Do you know the vega-notional convention and why a variance swap is convex in vol?
