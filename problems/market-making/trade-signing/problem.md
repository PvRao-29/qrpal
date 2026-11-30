---
title: Signing the Tape
difficulty: Medium
order: 10
minutes: 20
tags: microstructure, order flow, imbalance
refs: Max Dama on Automated Trading, §7.7 (Extra: Measuring Impact: step 5 and the classification loop in the code); Lee & Ready (1991), Inferring trade direction from intraday data, Journal of Finance 46
---
A public trade print gives a price and a size, but not who crossed the spread. Effective spreads, price impact
and order-flow signals all need that sign, so the first step of almost any microstructure study is to infer it
from the tape.

`events` is a merged, time-ordered tape. Each event is one of

- `["Q", bid, ask]`: the best bid and ask have changed. This quote **prevails** until the next `"Q"` event.
- `["T", price]`: a trade at `price`.

```
classify(events: list) -> list      # one "B" or "S" per trade, in tape order
```

Label each trade `"B"` (buyer-initiated) or `"S"` (seller-initiated) with these rules, applied in this order:

1. **Quote rule.** If at least one quote has appeared, compare the trade price with the midpoint of the
   prevailing quote: above the mid is `"B"`, below the mid is `"S"`.
2. **Tick rule.** If the price is exactly at the mid, or no quote has appeared yet, compare it with the price of
   the **previous trade** on the tape (the one immediately before it, whichever rule labelled that one): a higher
   price is `"B"`, a lower price is `"S"`, and an equal price takes the **same label as the previous trade**.
3. **Nothing to compare with.** If the tick rule is needed and there is no previous trade, the label is `"B"`.

### Example
```
events = [
    ["T", 100],         # no quote, no earlier trade                          -> "B"
    ["T", 99],          # no quote yet: down-tick                             -> "S"
    ["Q", 99, 101],     # mid 100
    ["T", 101],         # above the mid                                       -> "B"
    ["T", 99],          # below the mid                                       -> "S"
    ["T", 100],         # at the mid: up-tick from 99                         -> "B"
    ["T", 100],         # at the mid, same price: same label as the last one  -> "B"
    ["Q", 100, 102],    # mid 101
    ["T", 100],         # below the new mid: the quote rule decides           -> "S"
    ["Q", 99, 101],     # mid 100
    ["T", 100],         # at the mid, same price: same label as the last one  -> "S"
]
classify(events) -> ["B", "S", "B", "S", "B", "B", "S", "S"]
```

Look at the last trade. The last time the trade price *changed* it went up (99 to 100), but the rule here does
not look that far back: an unchanged price copies the label of the trade before it, and that trade was a sell.

### Follow-up: order flow
Now every trade carries a size: `["T", price, size]`. Sign the trades exactly as before.

```
signed_volume(events: list) -> float      # total size of the "B" trades minus total size of the "S" trades
flow_imbalance(events: list) -> float     # signed volume divided by total volume; None if nothing traded
```

With sizes 300, 200, 500, 100, 400, 100, 300, 100 on the eight trades above, the buys total 1300 and the sells
700:

```
signed_volume(events_with_sizes)   -> 600
flow_imbalance(events_with_sizes)  -> 0.3
```

### Constraints
- Up to \(10^5\) events. All prices are positive **integers** (think of them as ticks) and `bid < ask`, so the
  mid may fall halfway between two ticks. Compare exactly; do not use a tolerance.
- A trade may print outside the prevailing quotes (the quote can be stale). The rules still apply.
- Sizes are positive integers. `classify` returns `[]` and `signed_volume` returns 0 when there are no trades.
- Labels must match exactly; `flow_imbalance` is checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you turn a verbal rule into a small state machine and say exactly what state it carries (the prevailing
  mid, the previous trade's price, the previous trade's label)?
- Do you ask about the cases the rule does not obviously cover: a trade at the mid, a trade before any quote,
  the first trade of the day?
- Do you know why the sign matters (signed flow predicts short-horizon returns) and how the inference goes
  wrong on real data (stale quotes, midpoint and hidden-order trades, timestamps that are out of order)?
