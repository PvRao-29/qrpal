---
title: Delta, Gamma and Vega Neutral
difficulty: Medium
order: 11
minutes: 20
tags: greeks, delta hedging, vega
refs: Zhou, ch. 6.2 (The Greeks)
---
A trader's book holds options at several strikes and expiries. The stock can remove delta but has no gamma or
vega, so those must be hedged with other options, and every option you add brings delta back with it. The order
of operations matters, and so does the choice of hedging options.

Everything is priced with Black–Scholes at one flat volatility \(\sigma\), with continuous dividend yield \(q\) and
continuously compounded rate \(r\). A position is `[kind, K, T, qty]` (`kind` is `"call"` or `"put"`, `qty` is the
number of options held, negative if short). Greeks are per unit as in the Black–Scholes problem: delta
\(\partial V/\partial S\), gamma \(\partial^2V/\partial S^2\), vega \(\partial V/\partial\sigma\) per unit of vol.

```
book_greeks(S, r, q, sigma, book) -> dict              # keys "value", "delta", "gamma", "vega" of the whole book
neutralize(S, r, q, sigma, book, hedge1, hedge2) -> list or None
```

`neutralize` returns `[n1, n2, shares]`: the number of `hedge1` options, `hedge2` options (each given as
`[kind, K, T]`) and shares to add so that the book's gamma, vega **and** delta are all zero. If the two hedging
options cannot neutralise gamma and vega independently (their gamma and vega vectors are parallel, up to a relative
tolerance of \(10^{-9}\) on the determinant), return `None`.

### Example
```
book_greeks(100, 0.05, 0, 0.2, [["call", 100, 1, -10]])
  -> {"value": -104.505835..., "delta": -6.368306..., "gamma": -0.187620..., "vega": -375.240346...}
neutralize(100, 0.05, 0, 0.2, [["call", 100, 1, -10]], ["call", 100, 0.5], ["put", 90, 2])  -> [4.5718658..., 6.4595363..., 4.8811979...]
neutralize(100, 0.05, 0, 0.2, [["call", 100, 1, -10]], ["call", 95, 1], ["put", 110, 1])    -> None
```
The last call returns `None`: two options with the same expiry have the same ratio of vega to gamma.

### Follow-up: delta and gamma only
With a single hedging option, make the book gamma-neutral and then delta-neutral with the stock.

```
gamma_hedge(S, r, q, sigma, book, hedge) -> list    # [n, shares]
```

### Constraints
- Up to 20 positions; \(1 \le S, K \le 10^4\), \(0.5 \le K/S \le 2\), \(0.02 \le T \le 5\), \(|r|, q \le 0.1\),
  \(0.05 \le \sigma \le 1\). Quantities are any reals.
- Answers are compared with a relative tolerance of \(10^{-7}\) and an absolute tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you hedge gamma and vega with options first and delta with the stock last, and see why the other order fails?
- Do you know that \(\text{vega} = \Gamma S^2\sigma T\) under flat vol, so one expiry cannot separate the two?
- Can you set this up as a small linear system and recognise when it is singular?
