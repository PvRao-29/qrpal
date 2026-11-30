### The idea
Standardise all three variables. Then the regression of \(y\) on \((x_1, x_2)\) is a function of the three
correlations alone, and "these three numbers are possible" is the statement that a \(3 \times 3\) correlation
matrix is positive semidefinite. The two facts are one: the determinant of that matrix is
\((1 - r_{12}^2)(1 - R^2)\).

### Derivation
With \(R_{xx} = \begin{pmatrix} 1 & r_{12} \\ r_{12} & 1 \end{pmatrix}\) and \(c = (r_1, r_2)^\top\), the normal
equations give \(\beta = R_{xx}^{-1} c\) and

$$R^2 = c^\top R_{xx}^{-1} c = \frac{r_1^2 + r_2^2 - 2 r_1 r_2 r_{12}}{1 - r_{12}^2}.$$

The full matrix has determinant \(1 + 2 r_1 r_2 r_{12} - r_1^2 - r_2^2 - r_{12}^2 = (1 - r_{12}^2)(1 - R^2)\), so
valid means \(R^2 \le 1\). Solving \(\det \ge 0\) for \(r_{12}\):

$$r_1 r_2 - \sqrt{(1 - r_1^2)(1 - r_2^2)} \;\le\; r_{12} \;\le\; r_1 r_2 + \sqrt{(1 - r_1^2)(1 - r_2^2)}.$$

**Highest.** At either end \(\det = 0\), so \(R^2 = 1\): \(y\) lies in the plane of \(x_1, x_2\). At least one
end has \(|r_{12}| < 1\), so 1 is attained.

**Lowest.** Complete the square:

$$R^2 - r_2^2 = \frac{(r_1 - r_2 r_{12})^2}{1 - r_{12}^2} \ge 0,$$

and symmetrically for \(r_1^2\). So \(R^2 \ge \max(r_1^2, r_2^2)\), with equality at
\(r_{12} = r_{\text{weak}}/r_{\text{strong}}\), where the weaker signal is the stronger one plus noise. If
\(|r_1| = |r_2|\) that is \(r_{12} = \pm 1\): approached, never reached.

### Sanity checks
- \(r_{12} = 0\): \(R^2 = r_1^2 + r_2^2\). \((0.6, 0.8, 0)\) is a 3-4-5 triangle: \(R^2 = 1\).
- Equal signals: \(R^2 = 2r^2/(1 + r_{12})\). Positive correlation between them is redundancy, negative
  correlation is diversification.
- Two signals with \(r = 0.1\) each and \(r_{12} = -0.98\): \(R^2 = 1\). Two weak predictors can explain
  everything if their errors cancel.
- Suppressor: \(r_2 = 0\) gives \(R^2 = r_1^2/(1 - r_{12}^2) > r_1^2\). \(x_2\) knows nothing about \(y\) but
  knows the noise in \(x_1\).
- With \(|r_{12}| = 1\) the fit still exists (it is the one-regressor fit); only the coefficients are not unique.

### Usual mistakes
- Adding the two \(R^2\)s whatever \(r_{12}\) is, or capping the best case at \(r_1^2 + r_2^2\).
- Answering "at least 0": adding a regressor cannot lower \(R^2\), because the old fit is still available with a
  zero coefficient.
- Not checking that the three correlations are consistent.

### Follow-ups an interviewer asks next
- corr(X, Y) = 0.9 and corr(Y, Z) = 0.8: range of corr(X, Z)? (\(0.72 \pm \sqrt{0.19 \times 0.36}\), about 0.46
  to 0.98.)
- Geometric picture? (Correlations are cosines of angles between centred vectors. If \(y\) makes angles
  \(\theta_1, \theta_2\) with \(x_1, x_2\), then \(r_{12}\) runs from \(\cos(\theta_1 + \theta_2)\) to
  \(\cos(\theta_1 - \theta_2)\).)
- Partial correlation of \(y\) and \(x_1\) given \(x_2\)?
  (\((r_1 - r_2 r_{12})/\sqrt{(1 - r_2^2)(1 - r_{12}^2)}\).)
- \(n\) variables with one common pairwise correlation \(\rho\): how negative can it be? (\(-1/(n-1)\).)
