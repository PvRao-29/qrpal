---
title: Solving a Zero-Sum Game
difficulty: Medium
order: 5
minutes: 25
tags: zero-sum games, simplex method, minimax
---
In a **zero-sum** game the row player picks row \(i\), the column player picks column \(j\), and the column player
pays the row player `A[i][j]` (a negative entry is a payment the other way). A mixed strategy for the row player is
a probability vector \(x\) over rows; for the column player, \(y\) over columns.

The row player can guarantee \(\max_x \min_j \sum_i x_i A_{ij}\); the column player can hold the row player to
\(\min_y \max_i \sum_j A_{ij} y_j\). Von Neumann's minimax theorem says the two are equal: that number is the **value**
of the game, and strategies that achieve it are **optimal**.

```
game_value(A: list) -> float               # the value of the game
optimal_strategies(A: list) -> list         # [x, y]: optimal mixed strategies of the row and column player
```

For a game with two rows (or two columns) you can find the answer graphically: plot the payoff of each column
against the row player's probability of row 0 and take the highest point of their lower envelope. For larger games,
write it as a linear program and solve it with a simplex method you write yourself.

### Example
```
game_value([[1, -1], [-1, 1]])                       -> 0.0
optimal_strategies([[1, -1], [-1, 1]])               -> [[0.5, 0.5], [0.5, 0.5]]
game_value([[2, -1], [-1, 1]])                       -> 0.2
optimal_strategies([[2, -1], [-1, 1]])               -> [[0.4, 0.6], [0.4, 0.6]]
game_value([[3, 1], [4, 2]])                         -> 2.0             # a saddle point
optimal_strategies([[0, -1, 1], [1, 0, -1], [-1, 1, 0]]) -> [[0.3333, 0.3333, 0.3333], [0.3333, 0.3333, 0.3333]]
```
In the second game the row player plays row 0 with probability \(x\): column 0 pays \(3x - 1\), column 1 pays
\(1 - 2x\), and the lower envelope peaks where they cross, at \(x = 2/5\), value \(1/5\).

### Constraints
- \(1 \le m, n \le 6\), or \(m = 2\) with \(n \le 12\), or \(n = 2\) with \(m \le 12\). Entries are numbers with absolute
  value at most 100.
- Optimal strategies need not be unique (think of a game with two identical rows). `game_value` is tested on any
  game; `optimal_strategies` only on games where **both** optimal strategies are unique.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\)).

### What the interviewer is probing
- Can you write the row player's problem as an LP (maximise \(v\) subject to \(x^\top A_{\cdot j} \ge v\) for every
  column, \(x\) a probability vector) and see that the column player's problem is its dual?
- Do you know the standard trick of shifting the payoffs to make the value positive, and why it is harmless?
- Can you check an answer without trusting your solver: every column pays at least \(v\) against \(x\), every row
  at most \(v\) against \(y\)?
