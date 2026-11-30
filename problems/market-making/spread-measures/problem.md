---
title: Three Kinds of Spread
difficulty: Easy
order: 3
minutes: 10
tags: microstructure, slippage, market impact
refs: Max Dama on Automated Trading, §7.1 (Liquidity Impact: spread and depth), §7.6 (Practical Transaction Costs) and §7.7 (Extra: Measuring Impact)
---
"The spread" is three different numbers, depending on when you look.

- The **quoted spread** is what the screen shows before anyone trades: ask minus bid.
- The **effective spread** is what a trade actually paid. Trades can happen inside the quotes (price
  improvement, hidden orders) or beyond them (a large order that walks the book), so measure the trade price
  against the mid at the moment of the trade.
- The **realised spread** is what the liquidity provider on the other side has kept a little later, once the mid
  has had time to move. Measure the same trade price against the *later* mid.

Every trade has an aggressor, the side that crossed the spread. `side` is `"B"` when the trade was
**buyer-initiated** (someone bought from a resting offer) and `"S"` when it was **seller-initiated**. Let
\(d = +1\) for `"B"` and \(d = -1\) for `"S"`. All three functions return **basis points of the mid** (1 bp =
0.01%, so multiply the ratio by \(10^4\)).

```
quoted_spread_bps(bid: float, ask: float) -> float
effective_spread_bps(price: float, mid: float, side: str) -> float
realised_spread_bps(price: float, later_mid: float, side: str, mid: float) -> float
```

- `quoted_spread_bps`: ask minus bid, divided by the mid \((\text{bid} + \text{ask})/2\).
- `effective_spread_bps`: **twice** the signed distance of the trade price from `mid`, the mid at the time of
  the trade, divided by `mid`. "Signed" means multiplied by \(d\): it is positive when a buyer paid above the
  mid or a seller received less than the mid. The factor of two makes it comparable to a full bid-ask spread.
- `realised_spread_bps`: the same thing with the distance measured from `later_mid`, but still divided by the
  **original** `mid`.

### Example
The market is 99.98 bid, offered at 100.02, so the mid is 100.

```
quoted_spread_bps(99.98, 100.02)                  -> 4.0
effective_spread_bps(100.02, 100, "B")            -> 4.0     # a buy at the ask pays the whole quoted spread
effective_spread_bps(100.01, 100, "B")            -> 2.0     # a buy filled inside the quotes pays less
realised_spread_bps(100.02, 100.015, "B", 100)    -> 1.0     # the mid then rose 1.5 cents: the seller kept 1 bp
realised_spread_bps(100.02, 100.05, "B", 100)     -> -6.0    # the mid ran through the price: the seller lost
```

### Follow-up: where the rest went
The gap between what the aggressor paid and what the provider kept is the move in the mid. The **price impact**
of a trade is how far the mid moved *in the aggressor's direction*, in basis points of the original mid: positive
when the mid rose after a buy or fell after a sell.

```
price_impact_bps(mid: float, later_mid: float, side: str) -> float
realised_from_impact(effective_bps: float, impact_bps: float) -> float
```

The three measures are tied together by an exact identity. Work it out from the definitions, then use it in
`realised_from_impact`, which returns the realised spread of a trade given only its effective spread and its
price impact (all in basis points).

```
price_impact_bps(100, 100.015, "B")   -> 1.5
price_impact_bps(100, 99.97, "S")     -> 3.0     # the mid fell after a sell: positive impact
realised_from_impact(4.0, 1.5)        -> 1.0     # the first realised spread above
```

### Constraints
- \(0 < \text{bid} < \text{ask}\); `price`, `mid` and `later_mid` are positive; `side` is `"B"` or `"S"`.
- The trade price can be anywhere: at a quote, inside the spread, or outside it. Results can be negative.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) near zero).

### What the interviewer is probing
- Do you measure costs against the mid, sign them by who initiated the trade, and remember the factor of two
  that turns a half-spread into a spread?
- Do you see who earns what? The aggressor pays the effective spread; the market maker only keeps the realised
  spread, and the difference is the information in the trade.
- Can you say what a negative realised spread means for a backtest that assumes passive fills earn the quoted
  half-spread?
