---
title: Forward Variance and the Term Structure
difficulty: Medium
order: 16
minutes: 20
tags: forward variance, volatility surface, implied volatility
---
Implied vols for different expiries are not independent numbers. What adds up over time is variance:
\(\sigma_T^2T\), the **total implied variance**, is the variance you expect to realise from now to \(T\). The variance
between two expiries is the difference, and that **forward variance** can be read straight off the term structure.
If it comes out negative, the quotes contain a calendar arbitrage.

You get expiries \(0 < T_0 < T_1 < \dots < T_{n-1}\) (years) and at-the-money implied vols \(\sigma_0, \dots, \sigma_{n-1}\).

```
forward_vols(Ts: list, vols: list) -> list
interp_vol(Ts: list, vols: list, t: float) -> float or None
```

- `forward_vols` returns, for each \(i\), the vol over \([T_{i-1}, T_i]\) (with \(T_{-1} = 0\), so the first entry is
  \(\sigma_0\)): \(\sqrt{(\sigma_i^2T_i - \sigma_{i-1}^2T_{i-1})/(T_i - T_{i-1})}\). Where the forward variance is negative, the entry is
  `None`.
- `interp_vol` returns the implied vol at any \(t > 0\) when total variance is linear in \(t\) between pillars (constant
  forward variance on each interval). Before \(T_0\) the vol is \(\sigma_0\); after \(T_{n-1}\) the last interval's forward
  variance continues (with one pillar, the vol stays \(\sigma_0\)). Return `None` if the forward variance of the
  interval containing \(t\) is negative. At a pillar return that pillar's vol.

### Example
```
forward_vols([0.25, 0.5, 1.0], [0.2, 0.22, 0.21])   -> [0.2, 0.2383275..., 0.1994993...]
forward_vols([0.5, 1.0], [0.3, 0.2])                -> [0.3, None]         # 0.04 < 0.045
interp_vol([0.25, 0.5, 1.0], [0.2, 0.22, 0.21], 0.75) -> 0.2133854...
```

### Follow-up: a forward-starting option
A forward-start call is struck at \(k\,S_{T_a}\), a fraction \(k\) of the spot at the start date \(T_a\), and expires at
\(T_b > T_a\). In Black–Scholes with deterministic volatility, its price is
\(Se^{-qT_a}\,\text{BS}(1, k, T_b - T_a, r, q, \sigma_{ab})\) with \(\sigma_{ab}^2 = (w(T_b) - w(T_a))/(T_b - T_a)\), where \(w(t) = t\,\sigma(t)^2\) is the
interpolated total variance. Return `None` if \(\sigma_{ab}^2 \le 0\).

```
forward_start_call(S, k, Ta, Tb, r, q, Ts, vols) -> float or None
```

### Constraints
- \(1 \le n \le 50\), \(0 < T_i \le 30\), \(0.01 \le \sigma_i \le 2\); \(0 < t \le 40\); \(0.5 \le k \le 2\), \(|r|, q \le 0.1\).
- Answers are compared with a relative tolerance of \(10^{-9}\) and an absolute tolerance of \(10^{-12}\). No test has a
  forward variance within \(10^{-12}\) of zero.

### What the interviewer is probing
- Do you add variances, not vols, across time?
- Do you know that total implied variance must be non-decreasing in maturity, and why?
- Can you see that a forward-start option depends only on the forward vol between its two dates?
