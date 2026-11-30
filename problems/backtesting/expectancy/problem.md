---
title: Expectancy, Hit Rate and Breadth
difficulty: Easy
order: 4
minutes: 10
tags: expectancy, hit ratio, sharpe ratio, breadth
refs: Palomar, Backtesting Portfolios (Backtesting Statistics: Performance: hit ratio, average return from hits/misses; General characteristics: frequency of bets); Max Dama on Automated Trading, §6.1 (Single Strategy Allocation: the skewed die roll)
---
A strategy makes many bets. A fraction \(p\) of them win (the **hit rate**). A winning bet gains `avg_win` and a
losing bet loses `avg_loss`. Both are given as positive numbers in the same units, for example dollars or
basis points per bet.

**Expectancy** is the average PnL per bet. The **break-even hit rate** is the hit rate at which the expectancy
is exactly zero for that pair of win and loss sizes. Return both.

```
expectancy(p: float, avg_win: float, avg_loss: float) -> float
breakeven_hit_rate(avg_win: float, avg_loss: float) -> float
```

### Example
```
expectancy(0.4, 3.0, 1.0)     -> 0.6     # wins 40% of the time and still makes 0.6 per bet
expectancy(0.9, 1.0, 10.0)    -> -0.1    # wins 90% of the time and loses money
breakeven_hit_rate(3.0, 1.0)  -> 0.25
breakeven_hit_rate(1.0, 1.0)  -> 0.5
```

### Follow-up: from one bet to a year of bets
Treat one bet as a random draw with two outcomes: \(+\text{avg\_win}\) with probability \(p\) and
\(-\text{avg\_loss}\) with probability \(1 - p\).

**Sharpe ratio per bet.** The mean of that draw divided by its standard deviation. This is the standard
deviation of the two-outcome distribution itself: a model, not a sample, so there is no \(n - 1\) anywhere. Return
`None` if the standard deviation is zero (\(p\) is 0 or 1, so every bet has the same outcome).

```
sharpe_per_bet(p: float, avg_win: float, avg_loss: float) -> float
```

**Sharpe ratio per year.** The strategy makes `bets_per_year` bets a year, all **independent** of each other, and
the year's PnL is their sum (no compounding). Return the mean of the yearly PnL divided by its standard
deviation. Return `None` in the same case as above.

```
annual_sharpe_from_bets(p: float, avg_win: float, avg_loss: float, bets_per_year: float) -> float
```

```
sharpe_per_bet(0.6, 1.0, 1.0)                  -> 0.20412414...
annual_sharpe_from_bets(0.6, 1.0, 1.0, 100)    -> 2.04124145...
annual_sharpe_from_bets(0.51, 1.0, 1.0, 10000) -> 2.00040012...
sharpe_per_bet(1.0, 1.0, 1.0)                  -> None
```

### Constraints
- \(0 \le p \le 1\); `avg_win` \(> 0\) and `avg_loss` \(> 0\); `bets_per_year` \(> 0\).
- Floats are checked to a relative tolerance of \(10^{-9}\) (and an absolute tolerance of \(10^{-12}\) for
  answers that are zero).

### What the interviewer is probing
- Do you judge a strategy by its average PnL per bet instead of by how often it wins?
- Can you compute the mean and standard deviation of a two-outcome bet without looking anything up?
- Do you see that a small edge repeated many times independently is worth more than a large edge used rarely?
