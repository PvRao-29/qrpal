### The idea
In standard units the least-squares slope is the correlation, and a correlation is never bigger than 1 in
size. So the best linear guess for \(Y\) is always closer to average than \(X\) was, unless the two are
perfectly correlated.

### Derivation
The population least-squares line has slope \(\mathrm{Cov}(X, Y)/\mathrm{Var}(X) = \rho\,s_y/s_x\) and passes
through \((m_x, m_y)\):

$$\hat Y = m_y + \rho\,\frac{s_y}{s_x}\,(x - m_x) \quad\Longleftrightarrow\quad \frac{\hat Y - m_y}{s_y} = \rho\,\frac{x - m_x}{s_x} = \rho\,z.$$

The prediction error \(Y - \hat Y\) is uncorrelated with \(X\), so the variances add:
\(s_y^2 = \rho^2 s_y^2 + \mathrm{Var}(Y - \hat Y)\), which leaves \(\mathrm{Var}(Y - \hat Y) = (1 - \rho^2)\,s_y^2\). That is
\(1 - R^2\) of the variance. For a bivariate normal pair the error is normal and independent of \(X\), so in
z-units

$$Y \mid X \;\sim\; N\big(\rho z,\ 1 - \rho^2\big), \qquad
P(Y > m_y \mid z) = \Phi\!\left(\frac{\rho\,z}{\sqrt{1 - \rho^2}}\right).$$

### Sanity checks
- \(\rho = 0.6\), \(z = 2\): predicted z-score 1.2, conditional sd 0.8, probability \(\Phi(1.5) = 0.933\).
- \(\rho = 0\): predict the mean, probability \(\tfrac12\). \(\rho \to \pm1\): the probability tends to 1 or 0 for
  \(z \ne 0\), but stays at \(\tfrac12\) for \(z = 0\), which is why that corner has no sensible value.
- A fund with a 3-sd year and year-to-year correlation 0.1 is expected to be only 0.3 sd above average next
  year.
- The spread of \(Y\) has not shrunk: the predictions have variance \(\rho^2 s_y^2\) and the errors supply the
  remaining \((1 - \rho^2) s_y^2\).

### Usual mistakes
- Carrying the z-score across unchanged ("2 sd above on \(X\), so 2 sd above on \(Y\)"). That is the line with
  slope \(s_y/s_x\), which is not the regression line.
- Using \(\Phi(\rho z)\): the conditional standard deviation is \(\sqrt{1 - \rho^2}\), not 1.
- Telling a causal story ("success made them complacent"). Selection on a noisy measure is enough.
- Thinking it only runs forward in time. Predicting \(X\) from \(Y\) regresses to the mean in exactly the same
  way.

### Follow-ups an interviewer asks next
- Probability that \(Y\)'s z-score is below \(X\)'s z-score \(z > 0\)?
  (\(\Phi\big(z\sqrt{(1 - \rho)/(1 + \rho)}\big)\); for \(\rho = 0.6\), \(z = 2\): \(\Phi(1) = 0.84\).)
- You pick last year's top-decile funds. What do you expect this year? (Above average by \(\rho\) times last
  year's z-score: mostly luck is not repeated.)
- Does it mean everyone converges to the mean? (No. The overall spread is unchanged; the extremes are just
  different people.)
- What if \((X, Y)\) is not normal? (The line is still the best linear predictor; the probability formula is
  not guaranteed.)
