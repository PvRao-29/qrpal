---
title: Every Equilibrium of a 2x2 Game
difficulty: Easy
order: 2
minutes: 15
tags: nash equilibrium, mixed strategies, best response
---
In a two-player game with two strategies each, the row player gets `A[i][j]` and the column player `B[i][j]` when
row \(i\) meets column \(j\). A mixed strategy profile is a pair \((p, q)\): the row player plays row 0 with
probability \(p\) (row 1 otherwise), the column player plays column 0 with probability \(q\). It is a **Nash
equilibrium** if neither player can raise their expected payoff by changing their own probability alone.

Return all the Nash equilibria as a list of `[p, q]`, sorted by \(p\) and then by \(q\).

```
nash_2x2(A: list, B: list) -> list
```

**Degenerate games.** Some games have infinitely many equilibria (a whole segment, or more). This can only happen
when a player is indifferent between their two strategies against some **pure** strategy of the opponent. For
those games return only the equilibria in which each player either plays a pure strategy or plays **the** mixture
that makes the opponent exactly indifferent; if the opponent is indifferent whatever this player does, only this
player's two pure strategies count. (When there are finitely many equilibria, this rule returns all of them.)

### Example
```
nash_2x2([[1, -1], [-1, 1]], [[-1, 1], [1, -1]])  -> [[0.5, 0.5]]                     # matching pennies
nash_2x2([[2, 0], [0, 1]], [[1, 0], [0, 2]])      -> [[0, 0], [0.6667, 0.3333], [1, 1]]
nash_2x2([[1, 0], [1, 2]], [[2, 0], [0, 1]])      -> [[0, 0], [0.3333, 1], [1, 1]]     # degenerate
```
In the second game the row player is indifferent when \(2q = 1 - q\), so \(q = 1/3\); the column player is
indifferent when \(p = 2(1 - p)\), so \(p = 2/3\). In the third, every \(p \ge 1/3\) with \(q = 1\) is an
equilibrium: the segment's two ends are returned, plus the isolated equilibrium \((0, 0)\).

### Constraints
- Payoffs are integers with absolute value at most 20.
- Probabilities are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)); the list must be in the
  stated order and contain no duplicates.

### What the interviewer is probing
- Do you use the indifference principle the right way round: the row player's mixture is chosen to make the
  **column** player indifferent?
- Do you check pure equilibria by best responses, and see that a generic game has an odd number of equilibria?
- Can you reason about the degenerate case from the best-response graphs instead of dividing by zero?
