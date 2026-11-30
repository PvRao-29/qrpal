### The idea
The row player wants the mixture whose **worst** column is as good as possible. "Worst column at least \(v\)" is a
set of linear inequalities, so maximising \(v\) is a linear program. The column player's problem is exactly its
dual, and LP strong duality is the minimax theorem.

### Derivation
Row player: maximise \(v\) subject to \(\sum_i x_i A_{ij} \ge v\) for every \(j\), \(\sum_i x_i = 1\), \(x \ge 0\).

**Make it standard.** Add a constant \(c\) to every entry so that all are positive; the value rises by \(c\), no
strategy changes, and now \(v > 0\). Substitute \(u = x/v\): the constraints become \(A^\top u \ge 1\), \(u \ge 0\),
and \(\sum u_i = 1/v\). Maximising \(v\) is minimising \(\sum u_i\):

$$\min\ \mathbf 1^\top u \ \text{ s.t. } A^\top u \ge \mathbf 1,\ u \ge 0
\qquad\Longleftrightarrow\qquad
\max\ \mathbf 1^\top w \ \text{ s.t. } A w \le \mathbf 1,\ w \ge 0,$$

the second being the column player's problem with \(w = y/v\). The right-hand LP has the origin feasible, so a
plain simplex starts at once; the final tableau gives \(w\), and the \(u\) are the reduced costs of the slacks.
Then \(v = 1/\sum w_j - c\), \(y = w/\sum w\), \(x = u/\sum u\).

**Graphical method (two rows).** Each column \(j\) pays \(x A_{0j} + (1-x)A_{1j}\), a line in \(x\). The row
player picks the highest point of the lower envelope; the two lines crossing there are the column player's support,
and equalising the two rows on them gives \(y\).

**Certificate.** \(x\) and \(y\) are optimal with value \(v\) iff \(\min_j (x^\top A)_j \ge v \ge \max_i (A y)_i\).
Checking this needs no trust in the solver.

### Sanity checks
- Saddle point (an entry that is the minimum of its row and the maximum of its column): pure strategies, value
  equal to that entry.
- Symmetric game (\(A = -A^\top\)): value 0.
- Rock-paper-scissors where rock beats scissors for 2: \(x = (\tfrac14, \tfrac12, \tfrac14)\). Raising the reward
  of rock makes the opponent play **paper** more, and you play rock no more often.

### Usual mistakes
- Forgetting the shift: with a negative value the substitution \(u = x/v\) flips the inequalities.
- Reading \(x\) from the primal variables of the column player's LP (those are \(w\), i.e. \(y\)).
- Assuming optimal strategies are unique: two identical rows can be mixed in any proportion. The value is always
  unique.
- Solving "the indifference equations on all rows" for a game where some rows should not be played: the support
  has to be found, not assumed.

### Follow-ups an interviewer asks next
- *Complexity?* LP is polynomial (interior point / ellipsoid); simplex is fast in practice but exponential in the
  worst case.
- *General-sum games?* No LP: finding a Nash equilibrium is PPAD-complete; for two players use support enumeration
  or Lemke–Howson. Correlated equilibria, though, are again an LP.
- *How would you solve a huge zero-sum game approximately?* Fictitious play or regret matching: average strategies
  converge to equilibrium (the basis of poker solvers).
