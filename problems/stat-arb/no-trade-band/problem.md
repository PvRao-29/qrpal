---
title: The No-Trade Band
difficulty: Hard
order: 22
minutes: 50
tags: no-trade band, dynamic programming, transaction costs, mean reversion
---
With a cost per unit traded, chasing the signal's target position every period is a mistake: you would pay to go
there and pay again to come back when the signal mean-reverts. The optimal policy instead has a **no-trade band**:
inside it you hold, outside it you trade, and only to the edge of the band. Compute the band exactly for a small
model by dynamic programming.

**Model.** A signal moves between \(S\) states as a Markov chain: from state \(s\) it goes to \(s'\) with probability
`P[s][s']`. In state \(s\), a position \(x\) earns expected profit \(x\,\alpha_s - \gamma x^2\) for the period (the
\(\gamma x^2\) is a risk penalty). Positions are integers in \([-M, M]\). Each period:

1. you see the current state \(s\) and your position \(x\);
2. you move to any \(x' \in [-M, M]\), paying \(c\,|x' - x|\);
3. you earn \(x'\alpha_s - \gamma x'^2\); then the state moves.

There are \(H\) periods and nothing happens after the last one (no forced liquidation). Maximise the expected total.

```
no_trade_bands(P: list, alphas: list, gamma: float, cost: float, max_pos: int, horizon: int) -> list
optimal_value(P: list, alphas: list, gamma: float, cost: float, max_pos: int, horizon: int, s0: int, x0: int) -> float
```

- `no_trade_bands`: for the **first** period (all \(H\) periods still ahead), for each state \(s\), the positions \(x\) from
  which staying at \(x\) is optimal (ties count as optimal). Return them as `[lo, hi]`; you should be able to show that
  this set is always an interval.
- `optimal_value`: the optimal expected total over the \(H\) periods starting from state \(s_0\) with position \(x_0\).

### Example
```
no_trade_bands([[1]], [1], 0.1, 0.3, 10, 1)            -> [[3, 7]]
optimal_value([[1]], [1], 0.1, 0.3, 10, 1, 0, 0)       -> 1.2          # buy 3 (or 4): 2.1 - 0.9
no_trade_bands([[1]], [1], 0.1, 0.0, 10, 1)            -> [[5, 5]]     # free trading: just the target

P = [[0.7, 0.3, 0.0], [0.2, 0.6, 0.2], [0.0, 0.3, 0.7]]
no_trade_bands(P, [-1.0, 0.0, 1.0], 0.1, 0.3, 10, 1)   -> [[-7, -3], [-2, 2], [3, 7]]
no_trade_bands(P, [-1.0, 0.0, 1.0], 0.1, 0.3, 10, 10)  -> [[-5, -4], [-1, 1], [4, 5]]
```

With one period left the band around the myopic target \(\alpha/2\gamma = 5\) reaches \((c + \gamma)/2\gamma = 2\) units either side on
the integer grid; with ten periods
left the bands move toward each other, because a position you build now will mostly be held into states where the
signal has reverted.

### Constraints
- \(S \le 7\), \(M \le 15\), \(H \le 20\); probabilities, alphas, \(\gamma > 0\) and \(c \ge 0\) have at most 3 decimals and
  every row of `P` sums to 1.
- `optimal_value` is checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\)); bands exactly. No test has a
  one-unit trade whose gain is within \(10^{-9}\) of its cost unless the two are exactly equal in decimal arithmetic
  (that is a tie, and counts as "no trade").

### What the interviewer is probing
- Can you write the Bellman equation with the trading cost and the position as part of the state?
- Do you see why the value is concave in the position, why that makes the no-trade set an interval, and why from
  outside it you trade only to the nearest edge?
- Can you use that structure to cut the work from \(O(M^2)\) to \(O(M)\) per state and period, and explain how the
  band depends on cost, risk aversion and the signal's persistence?
