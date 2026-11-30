### The idea
The average of the \(k\) largest of \(S\) numbers is a maximum: the largest average over all ways of picking \(k\)
of them (with fractional weights for non-integer \(k\)). Each choice is linear in \(w\), so CVaR is convex and
piecewise linear, and the Rockafellar–Uryasev representation turns "minimise a maximum" into an LP with one
auxiliary variable per scenario plus one for the VaR.

### Derivation
For fixed \(w\), \(\phi(z) = z + \frac1k\sum_s (L_s - z)^+\) is convex in \(z\) with slope
\(1 - \#\{s : L_s > z\}/k\). The slope changes sign at the \(\lceil k\rceil\)-th largest loss (the VaR), where
\(\phi\) equals the fractional top-\(k\) average. Minimising jointly over \((w, z)\):

$$\min_{w, z, u}\; z + \frac1k\sum_s u_s \quad\text{s.t.}\quad u_s \ge -R_s\cdot w - z,\; u_s \ge 0,\; w \ge 0,\; \mathbf 1^\top w = 1 .$$

**A feasible start.** Eliminate the asset \(p\) with the largest mean through the budget
(\(w_p = 1 - \sum_{i\ne p}w_i\), adding \(\sum_{i \ne p} w_i \le 1\)), and write \(z = K - y\), \(y \ge 0\), with \(K\)
above every possible loss. Every constraint becomes "\(\le\) a non-negative number", so all slack variables form a
feasible basis at \(w = e_p\), \(y = 0\). A return target \(\bar R^\top w \ge m\) also has a non-negative right-hand
side, \(\mu_p - m\), exactly when it is feasible.

**Simplex.** Enter the first column with a negative reduced cost, leave by the minimum ratio, ties by the smallest
index (Bland), until no reduced cost is negative. Recompute the final basic solution from the original data to
remove accumulated rounding.

### Sanity checks
- \(k \le 1\): CVaR is the worst loss, and the problem is "maximise the worst-case return".
- \(k = S\) (\(\beta \to 0\)): CVaR is minus the mean return: put everything in the best-mean asset.
- At the optimum several of the worst losses are usually equal: the optimiser trades them off until they tie.
  The optimum is a vertex of that arrangement and often stays at the same vertex over a range of \(\beta\) (the
  visible tests at \(\beta = 0.9\) and \(0.93\) have the same weights and different CVaRs).
- The mirror-image example has a riskless combination; CVaR becomes a sure gain.

### Usual mistakes
- Averaging the worst \(\lceil k\rceil\) or \(\lfloor k\rfloor\) losses instead of weighting the boundary scenario
  by the fraction.
- Minimising VaR instead: it is not convex, has many local minima, and is not an LP.
- Forgetting that \(z\) is free (the VaR can be negative, a gain), or starting the simplex from an infeasible
  basis.
- Cycling on degenerate pivots (many right-hand sides are equal here): use Bland's rule or a lexicographic
  ratio test.

### Follow-ups an interviewer asks next
- *What is the dual?* Maximise over probability vectors \(q\) with \(q_s \le 1/k\) the worst-asset expected loss:
  CVaR is the worst expectation over distorted scenario weights capped at \(1/k\) (a coherent risk measure).
- *How does the CVaR frontier compare with the mean–variance frontier?* They coincide for elliptical returns;
  with skewed scenarios CVaR avoids negatively skewed assets that variance likes.
- *Large \(S\)?* The LP has \(S\) rows; use the dual simplex, interior point, or a smoothed CVaR with gradient
  methods. Sampling error in the tail is the bigger issue: only \(k\) scenarios determine the answer.
- *Which scenario drives the risk?* The binding constraints (\(u_s > 0\)) are the tail scenarios; their dual
  prices are \(1/k\), and the risk contribution of each asset is its average loss in them.
