### The idea
If you knew which assets end up at zero, the problem would be the closed-form budget-constrained one on the
others. The KKT conditions tell you whether a guess is right: the weights on the guessed-free assets must be
non-negative, and the multipliers on the guessed-zero assets must be non-negative (no asset at zero would
improve the objective if you let it in). An active-set method walks from guess to guess, never making the
objective worse, until both hold.

### Derivation
Lagrangian of the maximisation: \(\mu^\top w - \tfrac\gamma2 w^\top\Sigma w - \lambda(\mathbf 1^\top w - 1) + \nu^\top w\).
Stationarity \(\mu - \gamma\Sigma w - \lambda\mathbf 1 + \nu = 0\), with \(\nu \ge 0\), \(w \ge 0\),
\(\nu_iw_i = 0\). For a held asset \(\lambda = \mu_i - \gamma(\Sigma w)_i\): every held asset has the same
risk-adjusted marginal return. For an asset at zero, \(\nu_i = \lambda - \mu_i + \gamma(\Sigma w)_i \ge 0\): its
marginal return falls short by \(\nu_i\).

On a face (zero set \(Z\), free set \(F\)) solve
\(\begin{pmatrix}\gamma\Sigma_{FF} & \mathbf 1\\ \mathbf 1^\top & 0\end{pmatrix}\begin{pmatrix}x_F\\ \lambda\end{pmatrix} = \begin{pmatrix}\mu_F\\ 1\end{pmatrix}\).
If \(x \ge 0\): compute \(\nu_Z\); stop if all are \(\ge 0\), else release the most negative. If some \(x_i < 0\):
step from the current \(w\) towards \(x\) until the first weight hits zero (the ratio test), pin it, repeat.
The objective increases strictly at every proper step and the working sets cannot cycle without degeneracy, so
the method ends in finitely many steps.

### Sanity checks
- Nothing binds: the closed form \(w = w_{\text{gmv}} + \tfrac1\gamma\Sigma^{-1}(\mu - \tfrac ba\mathbf 1)\).
- \(\gamma \to 0\): everything in the asset with the largest \(\mu\) (a vertex of the simplex).
- \(\gamma \to \infty\): the long-only minimum-variance portfolio; equal \(\mu\) gives it for every \(\gamma\).
- \(\nu_i\) is the "hurdle": raise \(\mu_i\) by \(\nu_i\) and asset \(i\) is on the edge of entering. \(\lambda\) is
  the shadow price of the budget.

### Usual mistakes
- Clipping the unconstrained weights at zero and renormalising. It is feasible and usually wrong: the remaining
  weights should change too, because the dropped asset was hedging or diversifying them.
- Dropping all negative assets at once and solving again: the set of zeros at the optimum need not be the set of
  negatives of the unconstrained answer (assets can leave and re-enter).
- Getting the sign of \(\nu\) backwards, or reporting \(\nu_i \ne 0\) for a held asset.
- Treating a tiny negative weight (\(-10^{-17}\)) as a violation and looping forever: compare with a tolerance
  scaled to the data.

### Follow-ups an interviewer asks next
- *How does the solution change with \(\gamma\)?* Piecewise linearly in \(1/\gamma\), with breakpoints where an
  asset enters or leaves (the critical line algorithm traces exactly this).
- *Upper bounds (no position above 10%)?* The same method with two kinds of bound constraints; the multiplier of
  an upper bound has the opposite sign.
- *Why are long-only portfolios more stable out of sample?* The constraint acts like shrinkage of the
  covariance matrix: it cuts the large offsetting positions that estimation error creates (Jagannathan and Ma).
- *Large \(n\)?* Interior-point methods, or projected gradient on the simplex (projection in \(O(n\log n)\)).
