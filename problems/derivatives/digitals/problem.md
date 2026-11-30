---
title: Digitals as Tight Call Spreads
difficulty: Easy
order: 6
minutes: 12
tags: digital options, black-scholes, static replication
refs: Zhou, ch. 6.3 (Binary options)
---
A cash-or-nothing digital call pays 1 if \(S_T > K\) and nothing otherwise. Nobody can hedge a jump of size one
exactly, so desks book a digital as a tight call spread: buy \(1/\varepsilon\) calls at \(K - \varepsilon\), sell
\(1/\varepsilon\) at \(K\). That spread pays at least as much as the digital in every state, and converges to it as
\(\varepsilon \to 0\). The limit is also where the smile sneaks into the price.

Black–Scholes setting: volatility \(\sigma\), continuous dividend yield \(q\), continuously compounded rate \(r\),
expiry \(T\) years.

```
digital_prices(S: float, K: float, T: float, r: float, q: float, sigma: float) -> list
call_spread_digital(S: float, K: float, T: float, r: float, q: float, sigma: float, eps: float) -> float
```

- `digital_prices` returns `[cash_or_nothing, asset_or_nothing]`: the price of the claim paying 1 if \(S_T > K\), and
  of the claim paying \(S_T\) if \(S_T > K\).
- `call_spread_digital` returns the price of the over-replicating spread \(\big(C(K - \varepsilon) - C(K)\big)/\varepsilon\),
  with \(C\) the Black–Scholes call price at volatility \(\sigma\).

### Example
```
digital_prices(100, 100, 1, 0, 0, 0.2)              -> [0.46017216272297..., 53.98278372770...]
call_spread_digital(100, 100, 1, 0, 0, 0.2, 1.0)    -> 0.4701438...
call_spread_digital(100, 100, 1, 0, 0, 0.2, 0.01)   -> 0.4602714...
```

### Follow-up: a digital under a smile
Now each strike has its own implied volatility, \(\sigma(K')\), and near \(K\) the smile is a straight line:
\(\sigma(K') = \sigma + s\,(K' - K)\). The market prices every call with Black–Scholes at its own strike's vol. Return
the price of the cash-or-nothing digital implied by these call prices (the limit of the tight call spread).

```
smile_digital(S, K, T, r, q, sigma, skew) -> float
```
```
smile_digital(100, 100, 1, 0, 0, 0.2, -0.002)  -> 0.5395626...
```

### Constraints
- \(1 \le S, K \le 10^4\), \(0.2 \le K/S \le 5\), \(10^{-3} \le T \le 10\), \(|r|, q \le 0.1\), \(0.05 \le \sigma \le 1\);
  \(10^{-4}K \le \varepsilon \le 0.2K\); \(|s| \le 0.01\) per unit of strike.
- Prices are compared with a relative tolerance of \(10^{-8}\) and an absolute tolerance of \(10^{-14}\).

### What the interviewer is probing
- Do you know that the cash digital is \(e^{-rT}\Phi(d_2)\), the discounted risk-neutral probability of finishing in
  the money, and that the asset digital is the other half of the call?
- Can you replicate a discontinuous payoff with vanillas, and say which side the approximation errs on?
- Do you see that the digital is \(-\partial C/\partial K\) of the market's call prices, so that the skew adds
  \(-\text{vega} \times \partial\sigma/\partial K\)?
