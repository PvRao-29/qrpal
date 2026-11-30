---
title: Bidding on a Shared Value
difficulty: Medium
order: 8
minutes: 25
tags: auctions, common value, conditional expectation
refs: Max Dama on Automated Trading, §5.3 (Pitfalls: adverse selection)
---
An item is worth the **same** amount \(V\) to each of \(n\) bidders, but nobody knows \(V\). Each bidder \(i\) privately
observes a signal \(s_i\); the signals are independent Uniform(0, 1), and the value is their average,

$$V = \frac{1}{n}\sum_{i=1}^n s_i.$$

The item is sold by a sealed-bid **second-price** auction: the highest bid wins and pays the second-highest bid. Ties
have probability 0.

A **naive** bidder bids their best estimate of the value, \(E[V \mid s_i]\). The symmetric **equilibrium** is a
strictly increasing bid function \(b(s)\) such that bidding \(b(s_i)\) is a best reply when every rival uses \(b\).

```
equilibrium_bid(s: float, n: int) -> float
expected_profit(n: int, mine: str, others: str) -> float
```

`expected_profit` is the ex-ante expected profit (value minus price when you win, 0 when you lose; averaged over
all signals) of bidder 1 when bidder 1 uses the strategy `mine` and the other \(n - 1\) bidders all use `others`.
Each strategy is `"naive"` or `"equilibrium"`.

### Example
```
equilibrium_bid(0.6, 2)                          -> 0.6
equilibrium_bid(0.8, 4)                          -> 0.6
expected_profit(2, "equilibrium", "equilibrium") -> 0.0833333333     # 1/12
expected_profit(2, "naive", "naive")             -> 0.0416666667     # 1/24
expected_profit(5, "naive", "naive")             -> -0.0066666667    # -1/150: naive bidders lose
```
With \(n = 2\), naive bidders bid \(s/2 + 1/4\). The bidder with the higher signal \(x\) wins and pays \(y/2 + 1/4\)
where \(y\) is the other signal, while the item is worth \((x + y)/2\): profit \(x/2 - 1/4\), which averages to
\(\int_0^1 (x/2 - 1/4)\,x\,dx = 1/24\) per bidder.

### Constraints
- \(2 \le n \le 40\), \(0 \le s \le 1\).
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Do you see that **winning is news**: you win when the rivals' signals are low, so the value given that you win is
  below \(E[V \mid s_i]\)? That is the winner's curse, and naive bidding pays for it.
- Can you derive the equilibrium by asking when you are pivotal: the bid that matters is the one at which you tie
  with the best rival, so bid \(E[V \mid s_i = s, \text{best rival signal} = s]\)?
- Can you compute an expected profit as an integral over the joint law of your signal and the best rival's, and
  explain how it changes with \(n\)?
