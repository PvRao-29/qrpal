### The idea
Least squares sets one derivative to zero per coefficient, and each of those equations says "the residuals are
orthogonal to this regressor". The intercept's regressor is a column of ones, so its equation is "the residuals
sum to zero". Remove the intercept and you remove that equation.

### Derivation
With an intercept, \(Q(a, b) = \sum (y_i - a - b x_i)^2\):

$$\frac{\partial Q}{\partial a} = -2\sum e_i = 0, \qquad \frac{\partial Q}{\partial b} = -2\sum x_i e_i = 0.$$

These are the **normal equations**. The first gives \(a = \bar y - b\,\bar x\) (the line passes through the point
of means); substituting into the second gives \(b = S_{xy}/S_{xx}\). In matrix form they read
\(X^\top e = 0\).

Through the origin, \(Q(b) = \sum (y_i - b x_i)^2\) has a single condition \(\sum x_i e_i = 0\), so

$$b_0 = \frac{\sum x_i y_i}{\sum x_i^2}, \qquad \sum e_i = n\,(\bar y - b_0\,\bar x),$$

which is zero only by accident.

### Sanity checks
- Five points with an intercept: residuals \(-0.8, 0.6, 1.0, -0.6, -0.2\). Sum 0, and
  \(-0.8 + 1.2 + 3.0 - 2.4 - 1.0 = 0\).
- Through the origin: \(b_0 = 66/55 = 1.2\), twice the slope with an intercept, because the line is forced to
  climb from \((0, 0)\) to reach points that sit around \(y = 4\). The residuals sum to 2, not 0.
- If \(\bar x = 0\), then \(b_0\) equals the usual slope, but the residuals still sum to \(n\bar y\).

### Why \(R^2\) breaks without an intercept
\(R^2 = 1 - \mathrm{RSS}/\mathrm{TSS}\) compares your fit with the flat line \(\hat y = \bar y\). With an intercept
that flat line is one of the candidates, so \(\mathrm{RSS} \le \mathrm{TSS}\) and \(0 \le R^2 \le 1\). Through the
origin it is not: for the five points \(\mathrm{RSS} = 6.8\) against \(\mathrm{TSS} = 6\), so \(R^2 = -0.13\). Most
software then silently switches to the **uncentred** version \(1 - \mathrm{RSS}/\sum y_i^2 = 1 - 6.8/86 = 0.92\),
which looks far better than the 0.6 of the fit with an intercept although the fit is worse. Never compare
\(R^2\) across the two kinds of model.

### Usual mistakes
- Using \(S_{xy}/S_{xx}\) for the no-intercept slope: that is the slope of a different line.
- Assuming residuals always average to zero, and reading a non-zero average as a bug.
- Thinking the residuals are uncorrelated with \(y\). They are orthogonal to \(x\) and to \(\hat y\), not to
  \(y\): \(\sum y_i e_i = \mathrm{RSS}\).

### Follow-ups an interviewer asks next
- Regress the residuals on \(x\): slope and \(R^2\)? (Both exactly 0, by the normal equations.)
- When is dropping the intercept reasonable? (When theory says the mean is zero, as for short-horizon returns
  on a signal: you save a parameter and avoid fitting a drift that is noise.)
- Sum of the fitted values? (\(\sum \hat y_i = \sum y_i\) when there is an intercept.)
- Leverage of point \(i\)? (\(1/n + (x_i - \bar x)^2/S_{xx}\) with an intercept, \(x_i^2/\sum x_j^2\) without.)
