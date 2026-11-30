### The idea
Near its centre any smooth function of sample means is close to a linear function of them, and a linear
function of means is itself a mean, whose variance you know. So: linearise, then use \(\mathrm{Var}(\bar Z) = \mathrm{Var}(Z)/n\).
For a ratio the linear piece has a neat reading: \(\hat R - R \approx \overline{(X - RY)}/\mu_y\), the average
"residual" of the numerator after removing what the denominator explains.

### Derivation
With \(g(a, b) = a/b\), \(\nabla g = (1/b,\ -a/b^2)\) and \((\bar x, \bar y)\) having covariance
\(\frac1n\begin{pmatrix} v_x & c_{xy} \\ c_{xy} & v_y \end{pmatrix}\):

$$\mathrm{Var}(\hat R) \approx \frac{1}{n}\,\nabla g^\top \Sigma\, \nabla g = \frac{v_x - 2Rc_{xy} + R^2 v_y}{n\,\mu_y^2} = \frac{\mathrm{Var}(X - RY)}{n\,\mu_y^2}.$$

Plug-in version: with divide-by-\(n\) moments the numerator is exactly \(\frac1n\sum_i (x_i - \hat R y_i)^2\), because
those residuals average to zero. That form never subtracts two large numbers.

Bias: the second-order term is \(\tfrac12\big(g_{aa}v_x + 2g_{ab}c_{xy} + g_{bb}v_y\big)/n\) with \(g_{aa} = 0\),
\(g_{ab} = -1/b^2\), \(g_{bb} = 2a/b^3\):

$$E[\hat R] - R \approx \frac{R\,v_y - c_{xy}}{n\,\mu_y^2}.$$

### Sanity checks
- \(Y\) constant (\(v_y = c_{xy} = 0\)): the standard error is \(\sqrt{v_x/n}/|\mu_y|\), the numerator's alone.
- \(X = cY\) exactly: every residual is zero and so is the error, however noisy \(Y\) is.
- The bias has the sign of \(R v_y - c_{xy}\): by Jensen, \(1/\bar y\) is convex for \(\bar y > 0\), so noise in the
  denominator pushes the ratio up.

### Usual mistakes
- Dropping the covariance term. A P&L that scales with volume makes \(c_{xy}\) large and positive and the true
  error much smaller than the "independent" formula says.
- Using \(\mathrm{Var}(X)/\mu_y^2\) and \(\mathrm{Var}(Y)\mu_x^2/\mu_y^4\) with the wrong power of \(\mu_y\).
- Computing the sample covariance as \(\overline{xy} - \bar x\bar y\) with values near \(10^6\): the two terms agree in
  their first twelve digits.
- Applying the delta method when \(\mu_y\) is within a few standard errors of zero. Then \(\bar y\) can be tiny
  or change sign, \(\hat R\) has no finite variance at all, and the linear approximation is meaningless.

### Follow-ups an interviewer asks next
- *What is this for a Sharpe ratio?* The same move with \(g(\mu, m_2) = \mu/\sqrt{m_2}\); the answer involves
  the skewness and kurtosis because \(\mathrm{Var}(\hat m_2)\) does.
- *How else could you get the standard error?* Jackknife or bootstrap the ratio: no derivatives needed, and
  the jackknife variance of a smooth statistic agrees with the delta method to first order.
- *Why is the ratio of means better than the mean of daily ratios?* The mean of \(x_i/y_i\) weights a
  low-volume day as much as a busy one and is far noisier when \(y_i\) can be small.
- *Is \(\hat R\) consistent?* Yes, by the continuous mapping theorem, as long as \(\mu_y \ne 0\).
