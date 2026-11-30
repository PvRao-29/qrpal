### The idea
A recommendation is information: being told "swerve" tells the row player something about what the column player
was told. Obedience is optimal if, under that conditional distribution, no other action pays more. Multiply through
by the probability of the recommendation and every condition is **linear** in \(P\). So the correlated equilibria
form a polytope, and optimising any linear objective over them is a linear program.

### Derivation
Variables \(P_{ij} \ge 0\), \(\sum P_{ij} = 1\). Incentive constraints, one per (recommendation, deviation) pair:

$$\sum_j P_{ij}(A_{ij} - A_{i'j}) \ge 0 \quad (i \ne i'), \qquad \sum_i P_{ij}(B_{ij} - B_{ij'}) \ge 0 \quad (j \ne j').$$

That is \(m(m-1) + n(n-1)\) constraints over \(mn\) variables. Objective \(\sum P_{ij}(w_1A_{ij} + w_2B_{ij})\).

**A free starting point.** The incentive constraints are homogeneous: they define a cone. Add a constant \(K\) to the
objective so every coefficient is positive and relax \(\sum P = 1\) to \(\sum P \le 1\). Now \(P = 0\) is feasible, the
simplex can start from the slack basis, and the optimum has \(\sum P = 1\) (scaling a feasible point up raises a
positive objective, and the cone contains a distribution because a Nash equilibrium exists). Subtract \(K\).

**Degeneracy.** All but one right-hand side is 0, so many pivots do not move: use Bland's rule (or a lexicographic
ratio test), or the simplex can cycle.

**Certificate.** The dual is \(\min t\) subject to \(\sum_r \lambda_r G_r(i,j) + t \ge c_{ij}\), \(\lambda \ge 0\): a
dual-feasible \((\lambda, t)\) bounds every correlated equilibrium's objective by \(t\).

### Sanity checks
- Chicken \((6,6), (2,7), (7,2), (0,0)\): welfare 10.5 at \(P = \big(\tfrac12, \tfrac14, \tfrac14, 0\big)\), against 9 for
  the best Nash equilibrium.
- Prisoner's dilemma: defection is dominant, so the only correlated equilibrium is (defect, defect).
- Zero-sum games: every correlated equilibrium gives each player the value of the game.
- The welfare optimum is never below the best Nash equilibrium's welfare (every Nash equilibrium is feasible).

### Usual mistakes
- Conditioning on the recommendation and then forgetting to multiply back by its probability: dividing by
  \(P(\text{told } i)\) makes the constraint nonlinear and undefined when it is 0.
- Writing constraints only against the opponent's actions (that is a Nash condition for a product distribution).
- Missing the column player's constraints, or including \(i' = i\).
- Starting the simplex without a feasible basis for the equality \(\sum P = 1\).

### Follow-ups an interviewer asks next
- *Why does it matter?* Simple learning dynamics (regret matching) converge to the set of correlated equilibria, not
  to Nash equilibria; correlated equilibria are what you can expect from adaptive players.
- *Coarse correlated equilibrium?* Deviations decided before seeing the recommendation: fewer constraints, a bigger
  set, and what no-external-regret learning reaches.
- *Real-world mediators?* Traffic lights, exchange auction mechanisms, a shared public signal that coordinates
  market makers.
