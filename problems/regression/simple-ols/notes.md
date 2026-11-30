### The idea
Everything in simple regression is a statement about three numbers: \(S_{xx} = \sum (x_i - \bar x)^2\),
\(S_{yy}\) and \(S_{xy} = \sum (x_i - \bar x)(y_i - \bar y)\). The slope, the \(R^2\) and the reverse slope are
different ratios of the same three.

### Derivation
Minimise \(Q(a, b) = \sum (y_i - a - b x_i)^2\). \(\partial Q/\partial a = 0\) gives \(a = \bar y - b \bar x\), so
the line passes through \((\bar x, \bar y)\). Substituting and setting \(\partial Q/\partial b = 0\):

$$b = \frac{S_{xy}}{S_{xx}} = \frac{\mathrm{Cov}(x, y)}{\mathrm{Var}(x)} = \rho\,\frac{s_y}{s_x}.$$

The fitted values have sum of squares \(b^2 S_{xx} = S_{xy}^2 / S_{xx}\), so

$$R^2 = \frac{S_{xy}^2}{S_{xx} S_{yy}} = \rho^2.$$

Regressing \(x\) on \(y\) minimises horizontal misses and gives \(b' = S_{xy}/S_{yy} = \rho\, s_x/s_y\). Hence

$$b \cdot b' = \rho^2 = R^2 \quad\Longrightarrow\quad b' = \frac{R^2}{b},$$

and \(b = 0\) forces \(S_{xy} = 0\), so \(b' = 0\).

### Sanity checks
- The five points: \(b = 6/10\), \(b' = 6/6 = 1\), product \(0.6 = R^2\). Inverting the line would have said
  \(1/0.6 = 1.67\).
- Drawn on the same axes, the \(x\)-on-\(y\) line has slope \(1/b' = b/R^2\): always at least as steep as the
  \(y\)-on-\(x\) line. They coincide only when \(|\rho| = 1\); at \(\rho = 0\) they are perpendicular.
- In standard units the slope is \(\rho\): a father 2 sd above average predicts a son \(2\rho\) sd above. That
  shrinkage is regression to the mean, and it runs in both directions.
- \(b\) and \(R^2\) do not care whether variances divide by \(n\) or \(n - 1\).

### Usual mistakes
- Answering \(1/b\) for the reverse slope. That treats the fitted line as an exact relation you can invert;
  least squares is not symmetric in \(x\) and \(y\).
- Treating the slope as the correlation. They are equal only when \(s_x = s_y\).
- Dividing by zero when \(b = 0\) instead of noticing the covariance is zero.

### Follow-ups an interviewer asks next
- When does slope equal correlation? (When \(s_x = s_y\), e.g. both standardised.)
- Minimum-variance hedge ratio of asset A with asset B? (\(\rho\, \sigma_A/\sigma_B\): the slope of A on B.)
- You double every \(x\). What changes? (Slope halves, intercept and \(R^2\) unchanged.)
- No intercept? (Slope becomes \(\sum x_i y_i / \sum x_i^2\), and residuals need not sum to zero.)
