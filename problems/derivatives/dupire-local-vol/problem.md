---
title: Dupire Local Volatility on a Grid
difficulty: Hard
order: 24
minutes: 45
tags: local volatility, finite differences, volatility surface
---
Black–Scholes with one volatility cannot fit a smile. Dupire's insight: there is exactly one diffusion
\(dS = (r - q)S\,dt + \sigma_{loc}(S, t)S\,dW\) that reproduces every European call price, and its volatility function can
be read off the price surface by differentiating it, once in maturity and twice in strike. This is the engine of
local-vol models, and also a lesson in how badly numerical differentiation amplifies noise.

You get call prices on a grid: `prices[j][i]` \(= C(K_i, T_j)\) for strictly increasing strikes `strikes` and
maturities `maturities` (neither evenly spaced in general), with continuously compounded rate \(r\) and dividend
yield \(q\). At each **interior** node (\(1 \le i \le n - 2\), \(1 \le j \le m - 2\)):

- \(C_K\) and \(C_{KK}\): derivatives at \(K_i\) of the quadratic through the three quotes \(K_{i-1}, K_i, K_{i+1}\) at maturity \(T_j\);
- \(C_T\): derivative at \(T_j\) of the quadratic through the three maturities \(T_{j-1}, T_j, T_{j+1}\) at strike \(K_i\);
- \(\sigma_{loc}^2 = \dfrac{C_T + (r - q)K_iC_K + qC}{\tfrac12K_i^2C_{KK}}\), and \(\sigma_{loc}\) is its square root; if the denominator is
  \(\le 0\) or the numerator is \(< 0\), the node has no local vol: `None`.

```
local_vol_grid(strikes: list, maturities: list, prices: list, r: float, q: float) -> list
```

Return a list with one row per interior maturity, each with one entry per interior strike.

### Example
```
local_vol_grid([90, 100, 110], [0.5, 1.0, 1.5],
               [[14.0, 7.0, 3.0], [17.0, 10.5, 6.0], [19.0, 13.0, 8.5]], 0.0, 0.0)   -> [[0.24494897...]]
```
Here \(C_T = (13 - 7)/1 = 6\), \(C_{KK} = (17 - 21 + 6)/100 = 0.02\), so \(\sigma_{loc}^2 = 6/(\tfrac12 \cdot 100^2 \cdot 0.02) = 0.06\).

### Constraints
- \(3 \le n \le 80\), \(3 \le m \le 40\); strikes in \([1, 10^4]\), maturities in \((0, 10]\); \(|r|, q \le 0.1\).
- Most tests compare with the exact output of this rule at a relative tolerance of \(10^{-7}\) (absolute \(10^{-10}\));
  three (named so) build the prices from a model whose local vol is known in closed form (flat vol, a
  time-dependent vol, a displaced diffusion) and compare with it at a relative tolerance of \(2 \times 10^{-3}\).

### What the interviewer is probing
- Can you derive (or at least state and check) Dupire's equation from the forward Kolmogorov equation and
  Breeden–Litzenberger?
- Do you know the sanity checks: flat vol gives a flat local vol, a term structure gives \(\sigma(T)\), and a
  downward skew gives a local vol that is roughly **twice** as steep as the implied skew?
- Do you see why this is ill-posed on noisy quotes, and what practitioners do instead (fit an arbitrage-free implied
  surface first, or work in total implied variance)?
