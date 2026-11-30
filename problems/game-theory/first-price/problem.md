---
title: Shading Your Bid
difficulty: Medium
order: 7
minutes: 25
tags: auctions, bid shading, revenue equivalence
---
In a **first-price** sealed-bid auction the highest bidder wins and pays **their own bid**, so bidding your value
earns nothing: you have to shade. There are \(n\) bidders with independent values drawn from the distribution
\(F(v) = v^a\) on \([0, 1]\) (\(a = 1\) is the uniform). The seller sets a reserve price \(r\): a bid below \(r\) is
ignored. Ties have probability 0.

Find the **symmetric equilibrium**: a strictly increasing bid function \(b(v)\) such that, if every rival uses it,
bidding \(b(v)\) is your best reply when your value is \(v\). A bidder with \(v < r\) cannot profitably win and stays
out.

```
equilibrium_bid(v: float, n: int, a: float, reserve: float) -> float     # None if v < reserve
expected_revenue(n: int, a: float, reserve: float, auction: str) -> float
```

`expected_revenue` returns the seller's expected revenue when everyone plays the equilibrium of the given auction:
`"first"` (this game) or `"second"` (the second-price auction with the same reserve, where bidding your value is
dominant and the winner pays the larger of the reserve and the second-highest bid).

### Example
```
equilibrium_bid(0.6, 2, 1.0, 0.0)          -> 0.3           # two uniform bidders bid half their value
equilibrium_bid(0.9, 3, 2.0, 0.0)          -> 0.72
equilibrium_bid(1.0, 2, 1.0, 0.5)          -> 0.625
equilibrium_bid(0.4, 2, 1.0, 0.5)          -> None
expected_revenue(3, 1.0, 0.0, "first")     -> 0.5
expected_revenue(2, 1.0, 0.5, "second")    -> 0.4166666667  # 5/12
```

### Follow-up: what the bidder keeps
Return the equilibrium expected profit of a bidder with value \(v\) in the first-price auction (0 if \(v < r\)).

```
interim_utility(v: float, n: int, a: float, reserve: float) -> float
```

### Constraints
- \(1 \le n \le 20\), \(0.25 \le a \le 5\), \(0 \le r < 1\), \(0 \le v \le 1\). With \(n = 1\) the single bidder wins
  whenever they bid at least \(r\).
- At \(v = 0\) (with \(r = 0\)) the bid is 0.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you set up the bidder's problem against rivals who use \(b\), take the first-order condition and solve the
  differential equation (or guess a linear bid and verify it)?
- Do you see the equilibrium bid as an expectation: what you would expect to pay in a second-price auction, given
  that you win?
- Do you know revenue equivalence, its assumptions, and how to use it as a check on your algebra?
