---
title: Bidding Against the Owner
difficulty: Medium
order: 7
minutes: 20
tags: adverse selection, conditional expectation, optimisation
refs: Max Dama on Automated Trading, §3.6 (Math and Logic: bidding for a company), §3.1 (Market Making and Betting: the envelope swap) and §5.3 (Pitfalls: adverse selection)
---
You want to buy a company. To its current owner it is worth \(V\). The owner knows \(V\); you only know that it
is uniformly distributed on `[lo, hi]`. In your hands the company would be worth `multiplier` \(\times V\).

You make one take-it-or-leave-it bid \(b\). The owner accepts if and only if \(b \ge V\). If the bid is
accepted you pay \(b\) and receive something worth `multiplier` \(\times V\) to you. If it is rejected nothing
happens and your profit is 0.

```
expected_profit(lo: float, hi: float, multiplier: float, bid: float) -> float
```

Return your expected profit from bidding `bid`. The bid can be any non-negative number, including one outside
`[lo, hi]`.

### Example
```
expected_profit(0, 1, 1.5, 0.6)  -> -0.09
expected_profit(1, 3, 1.5, 2.0)  -> 0.125
```

### Follow-up: the best bid
```
optimal_bid(lo: float, hi: float, multiplier: float) -> float
```

Return the bid in `[lo, hi]` that maximises the expected profit. If several bids are optimal, return the
smallest of them.

```
optimal_bid(0, 1, 1.5)  -> 0       # worth 50% more to you, and you still should not bid
optimal_bid(1, 3, 1.5)  -> 2.0
```

### Constraints
- \(0 \le\) `lo` \(<\) `hi`, `multiplier` \(\ge 0\), `bid` \(\ge 0\).
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) near zero).

### What the interviewer is probing
- Do you condition on the bid being accepted? The owner sells only when \(V \le b\), so the company you end up
  with is worse than the average company.
- Can you handle every regime: the knife-edge multiplier when `lo` is 0, a corner versus an interior optimum,
  and what a floor under the value changes?
- Do you connect it to trading? A resting limit order is filled when the other side chooses to trade with it.
