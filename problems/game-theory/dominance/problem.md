---
title: Peeling Off Dominated Strategies
difficulty: Easy
order: 1
minutes: 10
tags: dominance, best response
---
Two players move simultaneously. The row player picks a row \(i\), the column player picks a column \(j\), and they
receive `A[i][j]` and `B[i][j]`. A strategy is **strictly dominated** if some other strategy of the same player
pays strictly more against **every** strategy the opponent still has. A rational player never plays one, and if
each player knows the other is rational, a strategy that becomes dominated once the opponent's dominated
strategies are gone can be removed too. Repeat until nothing is dominated.

```
iterated_dominance(A: list, B: list) -> list    # [surviving rows, surviving columns]
```

Here a strategy may only be dominated by another **pure** strategy. Return the surviving row indices and column
indices, 0-based and in ascending order.

### Example
```
A = [[3, 0], [5, 1]]          B = [[3, 5], [0, 1]]           # prisoner's dilemma
iterated_dominance(A, B)  -> [[1], [1]]

A = [[1, 1, 0], [0, 0, 2]]    B = [[0, 2, 1], [3, 1, 0]]
iterated_dominance(A, B)  -> [[0], [1]]
```
In the second game no row is dominated at first. Column 2 is dominated by column 1 (2 > 1 and 1 > 0). Without
column 2, row 0 dominates row 1 (1 > 0, 1 > 0). Against row 0 alone, column 1 dominates column 0.

### Follow-up: domination by a mixture
A strategy can also be strictly dominated by a **mixture** of two others even when neither of them dominates it
alone. Now remove a strategy whenever some mixture \(q \cdot s + (1 - q)\cdot s'\) of two other remaining
strategies of the same player, with \(0 \le q \le 1\), pays strictly more in expectation against every remaining
strategy of the opponent.

```
iterated_dominance_mixed(A: list, B: list) -> list
```
```
A = [[3, 0], [0, 3], [1, 1]]   B = [[2, 1], [1, 0], [0, 1]]
iterated_dominance_mixed(A, B)  -> [[0], [0]]
```
Row 2 is not dominated by row 0 or row 1, but the half-half mixture pays 1.5 against either column. Without row 2,
column 0 dominates column 1, and row 0 is the best reply to column 0.

### Constraints
- `A` and `B` have the same shape \(m \times n\) with \(1 \le m, n \le 5\); payoffs are integers with absolute value
  at most 20.
- In the follow-up every player has at most three strategies, so "dominated by a mixture of two others" is the same
  as "dominated by some mixed strategy".
- The result does not depend on the order in which you remove strategies (part of the question is to see why).

### What the interviewer is probing
- Do you apply dominance against the opponent's **remaining** strategies, and iterate to a fixed point?
- Can you explain why the order of removal does not matter for strict dominance (and why it does for weak
  dominance)?
- Do you know that a strategy can be dominated by a mixture without being dominated by any pure strategy, and
  how to test that?
