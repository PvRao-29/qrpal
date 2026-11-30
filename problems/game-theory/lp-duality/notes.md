### The idea
Any non-negative combination \(y\) of the constraints with \(A^\top y \ge c\) gives an upper bound \(b^\top y\) on the
objective. The dual asks for the best such bound, and strong duality says the best bound is attained. So an optimal
\(x\) comes with a **certificate** \(y\), and complementary slackness tells you where to look for it: only the
constraints that bind can carry a price.

### Derivation
**Weak duality.** For feasible \(x\) and \(y\): \(c^\top x \le (A^\top y)^\top x = y^\top A x \le y^\top b\). Both
inequalities use only signs (\(x, y \ge 0\)).

**Equality conditions.** \(c^\top x = b^\top y\) iff both inequalities are equalities, i.e.

$$y_i\,(b_i - A_i x) = 0 \ \ \forall i, \qquad x_j\,\big((A^\top y)_j - c_j\big) = 0 \ \ \forall j.$$

**The certificate.** Set \(y_i = 0\) on every slack row; for every \(x_j > 0\) require \((A^\top y)_j = c_j\). At a
nondegenerate vertex, the number of tight rows equals the number of positive \(x_j\) (\(n\) tight constraints in all),
so this is a square system with a unique solution. If it has \(y \ge 0\) and \(A^\top y \ge c\), then \(x\) and \(y\)
are both optimal; otherwise \(x\) is not optimal (at a nondegenerate vertex the simplex would find an improving
direction, which is exactly a violated dual constraint or a negative \(y_i\)).

**Unboundedness.** The primal is unbounded iff it is feasible and the dual is infeasible. In the simplex this shows
up as an entering column with no positive entry: you can move along it forever.

### Sanity checks
- The textbook two-product example: \(y = (0, \tfrac32, 1)\) and \(b^\top y = 18 + 18 = 36 = c^\top x\).
- Shadow prices: one more unit of the second resource is worth \(\tfrac32\), of the first nothing (it is not used up).
- If every \(c_j \le 0\), \(x = 0\) is optimal with \(y = 0\).

### Usual mistakes
- Writing the dual with the wrong inequality directions (for a max problem with \(\le\) rows and \(x \ge 0\), the dual
  is a min problem with \(\ge\) rows and \(y \ge 0\)).
- Requiring tight dual constraints for **all** \(j\), instead of only where \(x_j > 0\).
- Concluding "optimal" from \(y \ge 0\) alone without checking \(A^\top y \ge c\) on the zero components of \(x\).
- At a degenerate vertex the system is not square: \(y\) is not unique and you have to search among the
  solutions (a small LP).

### Follow-ups an interviewer asks next
- *Where does the minimax theorem come from?* The row player's LP and the column player's LP are each other's dual.
- *Sensitivity:* how far can \(b_2\) move before the optimal basis changes? Until a basic variable hits 0; within
  that range the value changes at rate \(y_2\).
- *Farkas' lemma:* either \(Ax \le b, x \ge 0\) has a solution, or some \(y \ge 0\) has \(A^\top y \ge 0\) and
  \(b^\top y < 0\). Duality in one line.
