---
title: Second-Price Auctions and Reserve Prices
difficulty: Easy
order: 4
minutes: 15
tags: auctions, order statistics, reserve price
---
A single item is sold by a **sealed-bid second-price auction**: each of \(n\) bidders submits a bid, the highest
bid wins, and the winner pays the **second-highest** bid (or the reserve price, if that is higher; see below).
Bidders' values are independent and Uniform(0, 1), and each bidder knows only their own value. Ties happen with
probability 0 and can be ignored.

**Part 1.** You have value `value` and bid `bid`. The other \(n - 1\) bidders bid their values. Return your expected
profit (value minus price if you win, 0 if you lose).

```
bidder_utility(value: float, bid: float, n: int) -> float
```

**Part 2.** Everyone bids their value, and the seller sets a reserve price `reserve`: bids below it are ignored,
the item goes unsold if every bid is below it, and the winner pays the larger of the reserve and the
second-highest bid. Return the seller's expected revenue.

```
expected_revenue(n: int, reserve: float) -> float
```

### Example
```
bidder_utility(0.8, 0.8, 2)   -> 0.32
bidder_utility(0.8, 0.6, 2)   -> 0.3
bidder_utility(0.8, 1.0, 2)   -> 0.3
expected_revenue(2, 0.0)      -> 0.3333333333    # E[second-highest of two uniforms] = 1/3
expected_revenue(2, 0.5)      -> 0.4166666667    # 5/12: the reserve raises revenue
expected_revenue(1, 0.5)      -> 0.25            # a single bidder pays the reserve when value >= 0.5
```

### Follow-up: choosing the reserve
The seller values the item at `seller_value` and keeps it if it goes unsold. Return the reserve price in
\([0, 1]\) that maximises the seller's expected payoff (revenue, plus `seller_value` when unsold).

```
optimal_reserve(n: int, seller_value: float) -> float
```

### Constraints
- \(1 \le n \le 200\); \(0 \le\) `value`, `reserve`, `seller_value` \(\le 1\); `bid` \(\ge 0\) (it may exceed 1).
- With \(n = 1\) there is no second bid: the single bidder pays the reserve (0 in Part 1).
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you show that bidding your value is a weakly dominant strategy, by comparing the outcomes of over- and
  under-bidding?
- Can you get the expected revenue from the distribution of the second-highest value, and handle the reserve?
- Do you see why the best reserve is above the seller's own value, and what it depends on (and does not)?
