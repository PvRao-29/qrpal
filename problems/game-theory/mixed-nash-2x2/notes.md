### The idea
In equilibrium a player who mixes must be indifferent between the strategies they mix over, otherwise they would
drop the worse one. So each player's mixture is pinned down by the **opponent's** payoffs: it is whatever makes the
opponent indifferent. Pure equilibria are found separately, by checking best responses cell by cell.

### Derivation
Let \(E(q) = q(A_{00} - A_{10}) + (1-q)(A_{01} - A_{11})\), the row player's gain from row 0 when the column player
plays column 0 with probability \(q\), and \(D(p) = p(B_{00} - B_{01}) + (1-p)(B_{10} - B_{11})\) the column
player's gain from column 0. The best-response correspondences are

$$p^*(q) = \begin{cases}1 & E(q) > 0\\ [0,1] & E(q) = 0\\ 0 & E(q) < 0\end{cases}, \qquad
q^*(p) = \begin{cases}1 & D(p) > 0\\ [0,1] & D(p) = 0\\ 0 & D(p) < 0.\end{cases}$$

Equilibria are the intersections of the two graphs. The mixed candidate is

$$q^\dagger = \frac{A_{11} - A_{01}}{A_{00} - A_{10} - A_{01} + A_{11}}, \qquad
p^\dagger = \frac{B_{11} - B_{10}}{B_{00} - B_{01} - B_{10} + B_{11}},$$

valid when strictly between 0 and 1. Check the nine pairs from \(\{0, 1, p^\dagger\} \times \{0, 1, q^\dagger\}\)
against the best-response conditions, in exact arithmetic so that "indifferent" means exactly zero.

### Sanity checks
- Matching pennies: \((\tfrac12, \tfrac12)\), the only equilibrium.
- Battle of the sexes: two pure equilibria and \((\tfrac23, \tfrac13)\). The row player, who likes \((0, 0)\) more,
  plays row 0 *more* often: their mixture is set by the column player's payoffs.
- A nondegenerate game has 1 or 3 equilibria, never 2 or 4 (the oddness theorem).

### Usual mistakes
- Solving for \(p\) from the row player's own indifference. Your mixture is chosen to make the *other* player
  indifferent; your own payoffs determine theirs.
- Reporting a "mixed equilibrium" with \(p^\dagger\) outside \([0, 1]\) (that game has a dominant strategy).
- Dividing by zero in a degenerate game instead of reading the best-response graphs.
- Comparing floats for indifference: \(E(q) = 0\) must be decided exactly.

### Follow-ups an interviewer asks next
- *What happens to the row player's equilibrium mixture if you raise the row player's own payoffs?* Nothing: only
  the column player's mixture moves. (A classic "inspection game" paradox: harsher fines change the inspector's
  behaviour, not the offender's.)
- *Is the mixed equilibrium stable?* Under best-response dynamics in coordination games it is not; in matching
  pennies the dynamics cycle around it.
- *Larger games?* Support enumeration: for every pair of equal-sized supports, solve the indifference equations and
  check that nothing outside the support pays more. In zero-sum games use linear programming instead.
