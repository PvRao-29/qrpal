---
title: Microprice
difficulty: Easy
order: 1
minutes: 10
tags: order book, fair value, imbalance
refs: Max Dama on Automated Trading, §4.7 (Weighted Midpoint) and §4.8 (Toolbox: Normalization)
---
The top of an order book shows a best bid of 100 for 300 lots and a best ask of 101 for 100 lots. The plain
midpoint says the instrument is worth 100.5. But the book is lopsided: only 100 lots have to trade at the ask
before the offer is gone and the market ticks up, against 300 at the bid before it ticks down.

The usual way to fold that in is the size-weighted midpoint, or **microprice**: a weighted average of the bid
and the ask in which **each price is weighted by the size resting on the opposite side**. Work out which way that
moves fair value in the example before you code it.

```
weighted_mid(bid: float, bid_size: float, ask: float, ask_size: float) -> float
```

Return `None` if both sizes are 0 (there is nothing to weight by).

### Example
```
weighted_mid(100, 300, 101, 100) -> 100.75    # heavy bid: fair value sits nearer the ask
weighted_mid(100, 250, 101, 250) -> 100.5     # balanced book: the ordinary mid
weighted_mid(99.5, 0, 100, 40)   -> 99.5      # nothing bid at all: fair value is the bid price
```

### Follow-up: the same number through the imbalance
The raw signal "bid size minus ask size" gets bigger whenever the whole book gets bigger, so it is normally
rescaled to lie between \(-1\) and \(1\):

$$I = \frac{Q_b - Q_a}{Q_b + Q_a}$$

where \(Q_b\) and \(Q_a\) are the bid and ask sizes.

```
imbalance(bid_size: float, ask_size: float) -> float            # None if both sizes are 0
mid_from_imbalance(bid: float, ask: float, imb: float) -> float
```

`mid_from_imbalance` must return the same microprice as `weighted_mid`, knowing only the two prices and the
imbalance. Derive the formula: how many half-spreads from the mid does the microprice sit?

```
imbalance(300, 100)               -> 0.5
mid_from_imbalance(100, 101, 0.5) -> 100.75
```

### Constraints
- \(0 < \text{bid} < \text{ask}\), sizes are \(\ge 0\), \(-1 \le \text{imb} \le 1\).
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you weight by the opposite side, and can you say why (which queue is likely to run out first)?
- Do you see that the microprice is the mid plus the imbalance times half the spread, so it can never leave the
  bid-ask range?
- Can you explain why the signal is hard to trade on the same instrument (joining the heavy side puts you at
  the back of a long queue) and where it is useful anyway?
