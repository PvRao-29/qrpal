---
title: Options on Futures (Black-76)
difficulty: Easy
order: 7
minutes: 12
tags: black-76, bachelier, greeks
refs: Zhou, ch. 6.4 (Forward and futures)
---
Most listed options on commodities, rates and indices are options on a futures price \(F\), not on a spot price.
A futures contract costs nothing to enter, so under the risk-neutral measure \(F\) has no drift at all. That one
fact turns Black–Scholes into Black's formula, with no dividend yield to model and the discounting applied only to
the payoff.

The futures price at the option's expiry, \(F_T\), is lognormal with \(E[F_T] = F\) and volatility \(\sigma\); the
option pays \((F_T - K)^+\) (call) or \((K - F_T)^+\) (put) at \(T\); \(r\) is continuously compounded.

```
black76(F: float, K: float, T: float, r: float, sigma: float, kind: str) -> float
black76_greeks(F: float, K: float, T: float, r: float, sigma: float, kind: str) -> dict   # "delta", "gamma", "vega"
```

Greeks are with respect to the **futures** price: `delta` \(= \partial V/\partial F\), `gamma` \(= \partial^2V/\partial F^2\),
`vega` \(= \partial V/\partial\sigma\) per unit of vol.

### Example
```
black76(20, 20, 4/12, 0.09, 0.25, "put")       -> 1.11664...
black76(100, 100, 1, 0, 0.2, "call")           -> 7.96556745...
black76_greeks(100, 100, 1, 0, 0.2, "call")    -> {"delta": 0.53982783..., "gamma": 0.01984762..., "vega": 39.6952547...}
```

### Follow-up: the normal (Bachelier) model
For spreads and rates that can go negative, desks quote a **normal** volatility \(\sigma_N\): \(F_T = F + \sigma_N W_T\),
with \(F_T\) normal, mean \(F\), standard deviation \(\sigma_N\sqrt T\) (in price units).

```
bachelier(F: float, K: float, T: float, r: float, sigma_n: float, kind: str) -> float
```
```
bachelier(100, 100, 1, 0, 10, "call")     -> 3.98942280...      # sigma_N sqrt(T) / sqrt(2 pi)
bachelier(-0.5, 0.25, 2, 0.01, 0.8, "put") -> 0.90378954...
```
Here \(F\) and \(K\) may be negative or zero.

### Constraints
- Black-76: \(0 < F, K \le 10^4\), \(0.05 \le K/F \le 20\), \(10^{-4} \le T \le 30\), \(|r| \le 0.15\),
  \(10^{-3} \le \sigma \le 2\). Bachelier: \(|F|, |K| \le 10^3\), \(10^{-4} \le \sigma_N\sqrt T\), \(|K - F| \le 30\,\sigma_N\sqrt T\).
- Prices are compared with a relative tolerance of \(10^{-9}\) and an absolute tolerance of \(10^{-13}\); Greeks
  with \(10^{-8}\) and \(10^{-12}\).

### What the interviewer is probing
- Do you see why the futures price is a martingale under the risk-neutral measure, and that Black-76 is
  Black–Scholes with \(q = r\)?
- Do you know that the futures delta \(e^{-rT}\Phi(d_1)\) is not the spot delta, and why a futures hedge needs fewer
  contracts than you think?
- Can you price in the normal model and explain when it is the right one (negative rates, spreads, short-dated ATM)?
