---
title: As-Of Join
difficulty: Medium
order: 7
minutes: 20
tags: two pointers, joins, look-ahead bias
refs: Max Dama on Automated Trading, §5.1 (Data: quote and trade records) and §5.3 (Pitfalls: timetravel); Palomar, Backtesting Portfolios (the seven sins: look-ahead bias)
---
Trades and quotes arrive as two separate, time-stamped series. To mark a trade against the market (was it
above or below the mid? what was the spread?) you need, for each trade, the quote that was **prevailing** when it
happened: the latest quote at or before the trade's timestamp.

```
asof_join(trade_times: list, quote_times: list, quote_values: list) -> list
```

Return one entry per trade, in order: the value of the latest quote whose time is \(\le\) the trade's time, or
`None` if no quote has arrived yet. With \(n\) trades and \(m\) quotes, aim for \(O(n + m)\).

- `trade_times` is sorted ascending and may contain repeats (several trades in the same millisecond).
- `quote_times` is strictly increasing; `quote_values[i]` is the quote published at `quote_times[i]`.
- A quote stamped exactly at the trade's time counts as "at or before".

### Example
```
quote_times  = [10, 20, 35]
quote_values = [100.0, 100.5, 101.0]
trade_times  = [5, 10, 19, 20, 34, 99]

asof_join(trade_times, quote_times, quote_values)
    -> [None, 100.0, 100.0, 100.5, 100.5, 101.0]
```

The trade at 19 gets the quote from 10, even though the quote at 20 is closer: that one had not been published
yet.

### Follow-up: stale quotes
A quote from ten minutes ago says little about the market now. Return `None` as well when the prevailing quote
is older than `max_age`, that is when `trade_time - quote_time > max_age`.

```
asof_join_tolerance(trade_times: list, quote_times: list, quote_values: list, max_age: int) -> list
```

```
asof_join_tolerance(trade_times, quote_times, quote_values, 9)
    -> [None, 100.0, 100.0, 100.5, None, None]     # the trade at 19 is exactly 9 after its quote: still fine
```

### Constraints
- Times are non-negative integers (say, milliseconds since the open); `max_age` \(\ge 0\).
- Up to 150,000 trades and 150,000 quotes. Scanning the quotes from the start for every trade is \(O(nm)\) and
  will not finish; a binary search per trade (\(O(n \log m)\)) is fine.
- Values are floats copied from the input, checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you use the fact that both series are sorted, so the matching quote only ever moves forward?
- Do you get the boundary right: at or before, never after?
- Can you explain why joining each trade to its *nearest* quote would quietly ruin a backtest?
