---
title: Correlated Equilibrium by Linear Programming
difficulty: Hard
order: 13
minutes: 40
tags: correlated equilibrium, simplex method, nash equilibrium
---
A mediator draws a cell \((i, j)\) of a two-player game from a distribution \(P\) and privately tells the row player
"play \(i\)" and the column player "play \(j\)". \(P\) is a **correlated equilibrium** if obeying is optimal for each
player given what their own recommendation tells them about the other's: for every row \(i\) and every alternative
row \(i'\),

$$\sum_j P_{ij}\,\big(A_{ij} - A_{i'j}\big) \ge 0,$$

and for every column \(j\) and alternative \(j'\), \(\sum_i P_{ij}\,(B_{ij} - B_{ij'}) \ge 0\). (A recommendation that is
never made imposes nothing.) Every Nash equilibrium is a correlated equilibrium, but there are usually many more.

**Part 1.** Check a distribution (a list of lists the shape of the game) against these constraints, with a tolerance of
\(10^{-9}\): each \(P_{ij} \ge -10^{-9}\), the entries sum to 1 within \(10^{-9}\), and each incentive sum is at least
\(-10^{-9}\).
```
is_correlated_equilibrium(A: list, B: list, P: list) -> bool
```

**Part 2.** Among all correlated equilibria, return the largest value of \(w_1 \cdot E[\text{row payoff}] + w_2 \cdot
E[\text{column payoff}]\). With \(w_1 = w_2 = 1\) this is the best total welfare; with \((1, 0)\), the best the row
player can get; with \((-1, -1)\), minus the worst welfare.
```
ce_optimum(A: list, B: list, w1: float, w2: float) -> float
```
The optimal distribution need not be unique; only the value is graded.

### Example
Chicken, with row/column 0 = swerve and 1 = drive on:
```
A = [[6, 2], [7, 0]]     B = [[6, 7], [2, 0]]
is_correlated_equilibrium(A, B, [[1/3, 1/3], [1/3, 0]])   -> True
is_correlated_equilibrium(A, B, [[1, 0], [0, 0]])         -> False     # told to swerve, you would rather drive
ce_optimum(A, B, 1, 1)                                    -> 10.5
ce_optimum(A, B, 1, 0)                                    -> 7.0
```
The best Nash equilibrium for welfare here gives 9, and the mixed one \(28/3\); the mediator gets 10.5 by never
recommending (drive, drive) and recommending (swerve, swerve) half the time.

### Constraints
- \(1 \le m, n \le 4\); payoffs are integers or short decimals with absolute value at most 100; \(|w_1|, |w_2| \le 5\).
- Part 2 is checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\)). Write your own LP solver (the
  simplex method), standard library only.

### What the interviewer is probing
- Can you write the incentive constraints as linear inequalities in \(P\), and see why the set of correlated
  equilibria is a polytope (while the Nash equilibria are not convex in general)?
- Can you pose the welfare question as an LP, handle the equality \(\sum P = 1\) and the zero right-hand sides
  (degeneracy), and solve it?
- Do you see why correlation can beat every Nash equilibrium, and how to sanity-check your answer against the
  Nash equilibria?
