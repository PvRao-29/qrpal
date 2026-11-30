---
title: Put–Call Parity Arbitrage
difficulty: Easy
order: 1
minutes: 10
tags: put-call parity, arbitrage, forwards
refs: Zhou, A Practical Guide to Quantitative Finance Interviews, ch. 6.1 (Put-call parity)
---
A European call minus a European put with the same strike \(K\) and expiry \(T\) pays \(S_T - K\) whatever happens:
it is a forward. So its price is pinned by the price of the stock and of a bond, with no model at all. When
quoted prices break that identity, there is a riskless trade.

Conventions: the stock trades at \(S\) and pays a continuous dividend yield \(q\); the risk-free rate \(r\) is
continuously compounded; \(T\) is in years. A **bond** here is a zero-coupon bond paying 1 at \(T\), worth
\(e^{-rT}\) today. Holding \(e^{-qT}\) shares today and reinvesting the dividends gives exactly one share at \(T\).

```
parity_gap(S: float, K: float, T: float, r: float, q: float, call: float, put: float) -> float
implied_forward(K: float, T: float, r: float, call: float, put: float) -> float
```

`parity_gap` returns \(\text{call} - \text{put} - (S e^{-qT} - K e^{-rT})\): zero when parity holds, positive when
the call is rich relative to the put. `implied_forward` returns the forward price \(F\) at which the quoted call and
put are consistent with parity, \(\text{call} - \text{put} = e^{-rT}(F - K)\).

### Example
```
parity_gap(100, 100, 1, 0, 0, 10, 8)           -> 2.0
implied_forward(100, 1, 0, 10, 8)              -> 102.0
parity_gap(50, 45, 0.5, 0.04, 0.01, 7.0, 1.2)  -> 0.1583163...
```

### Part 2: with bid and ask
Options now have a bid (where you can sell) and an ask (where you can buy); the stock and the bonds trade at their
fair prices. Find the riskless trade that collects money today and owes nothing at \(T\), if one exists.

```
parity_trade(S, K, T, r, q, call_bid, call_ask, put_bid, put_ask) -> list or None
```

Return `[calls, puts, shares, bonds, profit]`: the number of calls and puts bought (`+1` or `-1`), the shares bought
today (\(\pm e^{-qT}\)), the bonds bought (\(\pm K\), negative means you borrow), and the cash collected today
(positive). Return `None` when neither direction makes a strictly positive profit.

```
parity_trade(100, 100, 1, 0, 0, 10, 10.5, 7.5, 8)    -> [-1, 1, 1.0, -100.0, 2.0]
parity_trade(100, 100, 1, 0, 0, 9, 9.5, 9.5, 10)     -> None
```
In the second line buying the call at 9.5 and selling the put at 9.5 collects exactly 0, so the answer is `None`.

### Constraints
- \(0 < S, K \le 10^4\), \(0 < T \le 30\), \(-0.05 \le r, q \le 0.2\); quotes are non-negative with bid \(\le\) ask.
- Floats are compared with a relative tolerance of \(10^{-9}\) and an absolute tolerance of \(10^{-9}\). No test has
  a profit within \(10^{-9}\) of zero other than an exact zero.

### What the interviewer is probing
- Can you build the forward out of a call and a put, and price it from the stock and a bond without a model?
- Do you handle the dividend yield correctly (\(e^{-qT}\) shares, not one share)?
- With a spread, do you see that each direction of the trade has its own band, and that crossing the spread can
  eat the whole mispricing?
