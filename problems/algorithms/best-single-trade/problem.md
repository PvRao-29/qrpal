---
title: Best Single Trade
difficulty: Easy
order: 2
minutes: 15
tags: running aggregates, dynamic programming
refs: MIT Quant Bible, §7.5 (the maximum profit from a single transaction)
---
You have one instrument's prices for the day, in time order. With hindsight, what is the most a long-only trader
could have made per unit by **buying once and selling once later**? This "perfect foresight" number is a useful
ceiling: no timing rule that makes one round trip can beat it.

```
best_trade(prices: list) -> float
```

Return the largest value of `prices[j] - prices[i]` over all \(i < j\), or `0.0` if no such trade makes money
(including when there are fewer than two prices). One pass over the data.

### Example
```
best_trade([100.0, 98.5, 101.0, 99.0, 103.5, 102.0]) -> 5.0    # buy at 98.5, sell at 103.5
best_trade([10.0, 12.0, 4.0, 5.5])                   -> 2.0    # the low (4.0) comes after the high (12.0)
best_trade([5.0, 4.0, 3.0])                          -> 0.0
```

### Follow-up 1: when
Return the trade itself as `[buy_index, sell_index]`, or `None` if no trade has a strictly positive profit.

```
best_trade_days(prices: list) -> list
```

If several trades share the largest profit, return the one that **sells earliest**; if that still leaves a
choice, the one that **buys earliest**. The tests for this function use integer prices (ticks), so "the same
profit" is exact.

```
best_trade_days([100, 98, 101, 99, 103, 102]) -> [1, 4]
best_trade_days([1, 3, 1, 3])                 -> [0, 1]    # (0,1), (0,3) and (2,3) all make 2
best_trade_days([9, 7, 7, 3])                 -> None
```

### Follow-up 2: two round trips
Now you may make **at most two** round trips, and they must not overlap: the second buy happens at or after the
first sale. Return the largest total profit (`0.0` if nothing makes money).

```
best_two_trades(prices: list) -> float
```

```
best_two_trades([1.0, 4.0, 2.0, 7.0])           -> 8.0    # (1 -> 4) + (2 -> 7)
best_two_trades([1.0, 2.0, 3.0, 4.0])           -> 3.0    # one trade is all you need
best_two_trades([1.0, 5.0, 2.0, 3.0, 1.0, 6.0]) -> 9.0    # (1 -> 5) + (1 -> 6); the small rally is skipped
```

### Constraints
- Up to 200,000 prices, all positive. Float answers are checked to a relative tolerance of \(10^{-9}\).
- The largest hidden tests are far too long for a comparison of every pair of ticks. Each function should make
  one pass with a constant amount of state.

### What the interviewer is probing
- Do you turn "best pair \(i < j\)" into "for each \(j\), the best \(i\) so far", which is a running minimum?
- Do you avoid the trap of selling at the day's high and buying at the day's low regardless of their order?
- For two trades: can you name the states you can be in and update them in one pass, instead of trying every
  split point?
