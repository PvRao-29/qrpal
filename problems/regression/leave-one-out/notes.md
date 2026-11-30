### The idea
OLS fitted values are a fixed linear function of the responses, \(\hat y = Hy\). So you can ask what the fit
would do if one response were different without refitting anything, and "the fit without point \(i\)" turns out
to be the full fit with \(y_i\) moved to a cleverly chosen value.

### Derivation
Let \(m\) be the leave-one-out prediction \(\hat y_{(i)}\), from coefficients \(\hat\beta_{(i)}\). Build a modified
response \(\tilde y\) equal to \(y\) except \(\tilde y_i = m\). On the full data with \(\tilde y\), the coefficients
\(\hat\beta_{(i)}\) have zero error on row \(i\) and are already least-squares optimal on the other rows, so no
other coefficients can do better: \(\hat\beta_{(i)}\) **is** the full-data fit to \(\tilde y\). Read off row \(i\)
of \(H\tilde y\):

$$m = \sum_{j \ne i} h_{ij} y_j + h_{ii}\,m = \hat y_i - h_{ii} y_i + h_{ii}\,m
\quad\Longrightarrow\quad y_i - \hat y_{(i)} = \frac{y_i - \hat y_i}{1 - h_{ii}} = \frac{e_i}{1 - h_{ii}} .$$

$$\mathrm{LOOCV} = \frac1n\sum_i \left(\frac{e_i}{1 - h_{ii}}\right)^2, \qquad h_{ii} = a_i^\top (A^\top A)^{-1} a_i .$$

One fit, then \(O(p^2)\) per row. Never form the \(n \times n\) matrix \(H\).

**The same thing by Sherman-Morrison.** Deleting row \(i\) subtracts the rank-one matrix \(a_i a_i^\top\) from
\(A^\top A\). The inverse of a matrix after a rank-one change is the old inverse plus a rank-one correction, and
the correction is divided by \(1 - a_i^\top (A^\top A)^{-1} a_i = 1 - h_{ii}\). Working it through gives
\(\hat\beta_{(i)} = \hat\beta - (A^\top A)^{-1} a_i\, e_i/(1 - h_{ii})\), and the deleted residual follows.

**Ridge.** Ridge is OLS on the data with \(p\) extra rows \(\sqrt\lambda\,I\) and extra responses 0. Deleting a real
row leaves those alone, so the argument is unchanged with \(H_\lambda = X (X^\top X + \lambda I)^{-1} X^\top\).

### What leverage means
\(h_{ii} = \partial \hat y_i / \partial y_i\): how much of its own fitted value a point supplies. With one
regressor, \(h_{ii} = 1/n + (x_i - \bar x)^2/S_{xx}\), so leverage is about being far out in \(x\), not about
\(y\). The leverages add up to \(p\) (the trace of a projection), so the average is \(p/n\).
\(\mathrm{Var}(e_i) = \sigma^2 (1 - h_{ii})\): a high-leverage point drags the line to itself and shows a small
residual, which is exactly why the in-sample residual must be scaled up.

### Sanity checks
- Three points \((0,0), (1,1), (2,0)\): \(e = (-\tfrac13, \tfrac23, -\tfrac13)\), \(h = (\tfrac56, \tfrac13, \tfrac56)\),
  deleted residuals \((-2, 1, -2)\), as the refits gave.
- LOOCV \(\ge\) in-sample MSE always, since \(1/(1 - h)^2 \ge 1\). Five points: 1.456 against 0.48.
- Seven points near a line of slope 2 and an eighth at \(x = 12\) off it: \(h_{88} = 0.935\), its residual
  is \(-0.95\) but its deleted residual is \(-14.7\). In-sample MSE 1.78, LOOCV 29.5.
- Ridge with \(\lambda \to \infty\): every \(h_{ii} \to 0\), predictions \(\to 0\), LOOCV \(\to\) mean of \(y_i^2\).

### Usual mistakes
- Dividing the squared residual by \(1 - h_{ii}\) once (that is the variance correction, not the deleted
  residual), or by \(1 - p/n\) for every row (that is generalised cross-validation, an approximation).
- Building all of \(H\): \(O(n^2)\) memory for a diagonal you can get row by row.
- Using the shortcut when preprocessing depends on the data (standardising, choosing \(\lambda\), selecting
  variables inside the loop): the map from \(y\) to \(\hat y\) is then no longer one fixed matrix.
- Trusting leave-one-out on time series. Neighbouring rows share information, so the "unseen" point is not
  unseen.

### Follow-ups an interviewer asks next
- Leave out a block \(S\) instead of one row? (\(e_{(S)} = (I - H_{SS})^{-1} e_S\): same idea, a small matrix
  inverse per fold.)
- Effective degrees of freedom of ridge? (\(\mathrm{tr}(H_\lambda) = \sum_j d_j^2/(d_j^2 + \lambda)\), with
  \(d_j\) the singular values of \(X\).)
- How far does deleting point \(i\) move the coefficients? (By \((A^\top A)^{-1} a_i\, e_i/(1 - h_{ii})\); Cook's
  distance is that shift measured in standard-error units.)
- Why not use LOOCV to pick a trading model? (Serial dependence leaks; use walk-forward or purged, blocked
  folds.)
