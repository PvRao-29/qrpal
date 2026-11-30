---
title: Implied Volatility That Never Fails
difficulty: Medium
order: 10
minutes: 25
tags: implied volatility, root finding, numerical stability
---
Option markets quote volatility, not price: the implied vol is the \(\sigma\) at which Black–Scholes reproduces the
market price. A production implied-vol routine is called millions of times on whatever the feed delivers, so it
must never diverge, never return garbage for a price outside the arbitrage bounds, and still be accurate in the
far wings where vega is tiny and prices are \(10^{-50}\).

Black–Scholes setting with continuous dividend yield \(q\) and continuously compounded rate \(r\).

```
implied_vol(price, S, K, T, r, q, kind) -> float or None
```

Return the unique \(\sigma > 0\) with \(\text{BS}(S, K, T, r, q, \sigma, \text{kind}) = \text{price}\), or `None` if the
price is **on or outside** the no-arbitrage bounds, where no such \(\sigma\) exists:
\(\max(Se^{-qT} - Ke^{-rT}, 0) < C < Se^{-qT}\) for a call and \(\max(Ke^{-rT} - Se^{-qT}, 0) < P < Ke^{-rT}\) for a put.

### Example
```
implied_vol(10.450583572185565, 100, 100, 1, 0.05, 0, "call")   -> 0.2
implied_vol(1.754857377800764e-117, 100, 1000, 1, 0, 0, "call") -> 0.1
implied_vol(20.0, 100, 80, 1, 0, 0, "call")                     -> None   # exactly intrinsic
implied_vol(1e-40, 100, 40, 0.5, 0.01, 0, "put")                -> 0.0984998...
```

### Follow-up: normal implied vol
Invert the Bachelier price \(e^{-rT}\big[(F - K)\Phi(d) + s\varphi(d)\big]\), \(d = (F - K)/s\), \(s = \sigma_N\sqrt T\) (puts by
parity) for the normal vol \(\sigma_N\). The only bound is the lower one, \(e^{-rT}\max(F - K, 0)\) for a call.

```
implied_normal_vol(price, F, K, T, r, kind) -> float or None
```
```
implied_normal_vol(3.989422804014327, 100, 100, 1, 0, "call")   -> 10.0
implied_normal_vol(0.9, 1.0, 0.0, 1, 0.0, "call")               -> None
```

### Constraints
- \(1 \le S, K \le 10^4\), \(0.05 \le K/S \le 20\), \(10^{-3} \le T \le 10\), \(|r| \le 0.1\), \(0 \le q \le 0.1\).
  Every valid test price has an implied vol between 0.005 and 4, and prices go down to \(10^{-120}\).
- In-the-money prices carry a time value (price minus the lower bound) of at least \(10^{-6}\) times the price.
- Vols are compared with a relative tolerance of \(10^{-8}\) against the exact implied vol of the floating-point price
  you are given. `None` must be exact.

### What the interviewer is probing
- Do you know the bounds, and that the price is strictly monotone in \(\sigma\) between them, so the root is unique?
- Do you use a method that cannot diverge (a bracket, or a safeguarded Newton step), and do you know why plain
  Newton from \(\sigma = 0.2\) fails in the wings?
- Do you convert in-the-money prices to the out-of-the-money side by parity, and compute tails with `erfc`?
