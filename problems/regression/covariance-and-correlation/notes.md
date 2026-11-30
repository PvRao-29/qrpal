### The idea
Both numbers are averages of products of **deviations from the mean**. A deviation ignores a shift and scales
with the unit, and that one remark answers every "what if I change the units" question.

### Derivation
With \(S_{xy} = \sum (x_i - \bar x)(y_i - \bar y)\), \(S_{xx}\) and \(S_{yy}\) defined the same way,

$$\mathrm{cov}(x, y) = \frac{S_{xy}}{n - 1}, \qquad r = \frac{\mathrm{cov}(x, y)}{s_x s_y} = \frac{S_{xy}}{\sqrt{S_{xx} S_{yy}}}.$$

The \(n - 1\) cancels in \(r\): correlation does not care which convention you use, covariance does.

For the transformed variables, \((aX + b) - E[aX + b] = a\,(X - E[X])\). So

$$\mathrm{Cov}(aX + b,\ cY + d) = ac\,\mathrm{Cov}(X, Y), \qquad \mathrm{sd}(aX + b) = |a|\,\mathrm{sd}(X),$$

$$\mathrm{Corr}(aX + b,\ cY + d) = \frac{ac}{|a|\,|c|}\,\rho = \mathrm{sign}(ac)\,\rho.$$

Shifts never matter. Scales multiply the covariance and cancel out of the correlation, except for their sign.

### Sanity checks
- The five points: \(S_{xy} = 6\), so the covariance is \(6/4 = 1.5\) and \(r = 6/\sqrt{60} = 0.775\). Squared, that
  is the \(R^2 = 0.6\) of the line through the same points.
- \(|r| \le 1\) by Cauchy-Schwarz, with equality only when the points lie exactly on a line.
- Daily returns in percent instead of decimals: covariance up by \(10^4\), correlation unchanged. Go short one
  leg: both flip sign.
- \(y = x^2\) on a symmetric set of \(x\) has \(r = 0\). Zero correlation says "no **linear** relation", not
  "independent".

### Usual mistakes
- Dividing the covariance by \(n\), or mixing \(n\) in one place with \(n - 1\) in another when building \(r\).
- Returning \(\rho\) for a negative scale, or \(ac\rho\) (confusing the correlation rule with the covariance
  rule).
- Reading a covariance of 0.0002 as "small". It has units; only the correlation or the slope tells you how
  strong the relation is.
- Returning 0 for the correlation with a constant. It is \(0/0\): undefined.

### Follow-ups an interviewer asks next
- Slope of \(y\) on \(x\) in these terms? (\(\mathrm{cov}(x, y)/\mathrm{var}(x) = r\,s_y/s_x\).)
- \(\mathrm{Var}(aX + bY)\)? (\(a^2\,\mathrm{Var}X + b^2\,\mathrm{Var}Y + 2ab\,\mathrm{Cov}(X, Y)\).)
- \(X\) and \(Y\) independent with equal variance: \(\mathrm{Corr}(X, X + Y)\)? (\(1/\sqrt2\).)
- Is correlation transitive? (No. \(\mathrm{Corr}(X, Y) = \mathrm{Corr}(Y, Z) = 0.5\) allows \(\mathrm{Corr}(X, Z)\)
  anywhere from \(-0.5\) to 1.)
