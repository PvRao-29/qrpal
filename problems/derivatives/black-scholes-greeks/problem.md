---
title: Black–Scholes and the Greeks
difficulty: Easy
order: 5
minutes: 15
tags: black-scholes, greeks, numerical stability
refs: Zhou, ch. 6.1 (Black-Scholes formula) and 6.2 (The Greeks)
---
The Black–Scholes formula is the language of options: prices are quoted as implied volatilities and risk is
reported as Greeks. You should be able to write it, and its Greeks, from memory, and to implement it so that it
does not fall apart in the tails, where a careless \(1 - \Phi(x)\) returns zero.

The stock follows a geometric Brownian motion with volatility \(\sigma\) and continuous dividend yield \(q\); the
rate \(r\) is continuously compounded; \(T\) is the time to expiry in years.

```
bs_price(S: float, K: float, T: float, r: float, q: float, sigma: float, kind: str) -> float
```

`kind` is `"call"` or `"put"` (European).

### Example
```
bs_price(100, 100, 1, 0.05, 0, 0.2, "call")    -> 10.450583572185565
bs_price(100, 100, 1, 0.05, 0, 0.2, "put")     -> 5.573526022256971
bs_price(100, 1000, 1, 0, 0, 0.1, "call")      -> 1.75485737780...e-117
```

### Part 2: the Greeks
```
bs_greeks(S, K, T, r, q, sigma, kind) -> dict    # keys "delta", "gamma", "vega", "theta", "rho"
```

- `delta` \(= \partial V/\partial S\), `gamma` \(= \partial^2 V/\partial S^2\);
- `vega` \(= \partial V/\partial \sigma\) per unit of volatility (a move from 0.20 to 1.20, not one vol point);
- `theta` \(= \partial V/\partial t\) per year of calendar time, with \(S\) fixed: the change in value as time
  passes, which is \(-\partial V/\partial T\);
- `rho` \(= \partial V/\partial r\) per unit of rate.

```
bs_greeks(100, 100, 1, 0.05, 0, 0.2, "call")
  -> {"delta": 0.63683065..., "gamma": 0.01876201..., "vega": 37.5240346..., "theta": -6.41402754..., "rho": 53.2324815...}
```

### Follow-up: second-order Greeks
```
bs_second_order(S, K, T, r, q, sigma) -> dict    # keys "vanna" (d delta / d sigma) and "volga" (d vega / d sigma)
```
They are the same for a call and a put.

### Constraints
- \(1 \le S, K \le 10^4\), \(K/S\) between \(0.05\) and \(20\); \(10^{-6} \le T \le 30\); \(-0.02 \le r \le 0.15\);
  \(0 \le q \le 0.1\); \(10^{-4} \le \sigma \le 2\). Tested prices go down to \(10^{-120}\).
- Prices are compared with a relative tolerance of \(10^{-9}\) and **no** absolute tolerance. Greeks are compared
  with a relative tolerance of \(10^{-8}\) and an absolute tolerance of \(10^{-12}\).

### What the interviewer is probing
- Can you derive (or at least reconstruct) \(d_1\), \(d_2\) and the Greeks, including the identity
  \(Se^{-qT}\varphi(d_1) = Ke^{-rT}\varphi(d_2)\) that makes them short?
- Do you know the sign conventions (theta as calendar decay, vega per unit vol) and which Greeks are the same for
  calls and puts?
- Do you compute tail probabilities with `erfc` rather than \(1 - \Phi\)?
