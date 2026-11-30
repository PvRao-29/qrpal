---
title: Walking the Book
difficulty: Medium
order: 4
minutes: 20
tags: order book, slippage, execution
refs: Max Dama on Automated Trading, §7 (Execution: participation rate), §7.1 (Liquidity Impact) and §7.2 (Slicing Up Orders)
---
A marketable order does not trade at "the price". It takes whatever is resting at the best level, then the
next level, and so on until it is filled or the book is empty. The bigger the order, the further it walks and
the worse its average price.

`levels` is **one side** of an order book: a list of `[price, size]` pairs with the **best price first** (asks
in increasing price order if you are buying, bids in decreasing price order if you are selling). Your order
takes size from the levels in the order given.

```
fill(levels: list, qty: float) -> list        # [average_price, filled_qty]
```

- `average_price` is the total amount paid (or received) divided by the quantity filled.
- If the book holds less than `qty`, fill what is there and report the quantity actually filled.
- If nothing fills (`qty` is 0, or the book is empty) return `[None, 0]`.

### Example
```
asks = [[100.5, 200], [101, 300], [102, 500]]
fill(asks, 150)   -> [100.5, 150]
fill(asks, 400)   -> [100.75, 400]      # 200 at 100.5 and 200 at 101
fill(asks, 1500)  -> [101.4, 1000]      # only 1000 on offer
```

### Follow-up: what does size cost?
Measure the cost of a fill against the mid price `mid`, in basis points of the mid (1 bp = 0.01%), signed so
that **positive means worse for you**. The side is not passed in: if the best level is above `mid` you are
buying from asks, and if it is below `mid` you are selling into bids.

$$\text{slippage} = \pm\,\frac{\text{average price} - \text{mid}}{\text{mid}} \times 10^4
\qquad (+ \text{ for a buy},\ - \text{ for a sell})$$

```
slippage_bps(levels: list, qty: float, mid: float) -> float           # None if nothing fills
max_qty_within(levels: list, limit_bps: float, mid: float) -> float
```

`max_qty_within` returns the largest quantity \(q\) for which an order of size \(q\) has
`slippage_bps` \(\le\) `limit_bps`. **Fractional quantities are allowed** (you may take part of a level), and
\(q\) cannot exceed the total size in the book. Return `0.0` if no positive quantity qualifies (the limit is
tighter than the cost of the very first unit) or if the book is empty.

```
slippage_bps(asks, 400, 100)    -> 75.0
max_qty_within(asks, 90, 100)   -> 545.4545...    # the first two levels plus 45.45 of the 102s
max_qty_within(asks, 40, 100)   -> 0.0            # even one lot costs 50 bp

bids = [[99.5, 100], [99, 400]]
slippage_bps(bids, 300, 100)    -> 83.3333...     # sold at an average of 99.1667
```

### Constraints
- Up to \(10^4\) levels. Prices and sizes are positive, prices are strictly monotone (increasing for asks,
  decreasing for bids) and every level is on the same side of `mid`. `qty` \(\ge 0\) and may be fractional,
  `limit_bps` \(\ge 0\), `mid` \(> 0\).
- The tests never put `limit_bps` exactly at the slippage of the best level, where the answer jumps.
- `fill` and `slippage_bps` are checked to a relative tolerance of \(10^{-9}\), `max_qty_within` to \(10^{-7}\).

### What the interviewer is probing
- Do you separate the two costs: the half-spread that even one lot pays, and the depth cost that grows with size?
- Do you keep average price and marginal price apart? The limit is on the average, so the answer reaches past
  the first level whose own price breaches it.
- Can you solve for the crossing point inside a level in closed form instead of stepping one lot at a time?
