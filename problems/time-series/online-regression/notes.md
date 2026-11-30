### The idea
Each stored number is an EMA of a product (\(x^2\), \(xy\), \(y^2\)), so it is a weighted average over the whole
past with geometric weights. Any statistic that can be written in terms of those three averages can therefore be
updated in \(O(1)\) and read off at any time, with no history and no look-ahead.

### Derivation
After the updates, the pair seen \(j\) steps ago has weight \(\omega_j = w(1-w)^j\) (the first pair keeps the
leftover), and the weights sum to 1. Write \(\langle\cdot\rangle\) for that weighted average, so
\(\text{var}_x = \langle x^2\rangle\), \(\text{cov} = \langle xy\rangle\), \(\text{var}_y = \langle y^2\rangle\).

**Slope.** Minimise \(\langle (y - \beta x)^2\rangle = \text{var}_y - 2\beta\,\text{cov} + \beta^2\,\text{var}_x\).
Setting the derivative to zero:

$$\beta = \frac{\text{cov}}{\text{var}_x}.$$

**Correlation.** \(\rho = \dfrac{\text{cov}}{\sqrt{\text{var}_x\,\text{var}_y}}\), with \(|\rho| \le 1\) by
Cauchy-Schwarz.

**Residual variance.** Substitute \(\beta\) back:

$$\langle (y - \beta x)^2\rangle = \text{var}_y - \frac{\text{cov}^2}{\text{var}_x} = \text{var}_y\,(1 - \rho^2).$$

### Sanity checks
- After one pair the fit is exact: \(\beta = y/x\), \(\rho = \pm 1\), residual 0.
- `weight = 1` keeps only the latest pair. A small weight behaves like a long window: the weights have half-life
  \(\ln 2 / (-\ln(1-w)) \approx 0.69/w\) updates and the same average age as a rolling window of \(2/w - 1\) points.
- If \(y = 0.7x + \text{noise}\) with noise variance 1, a long stream settles near \(\beta = 0.7\) and residual
  variance 1, wobbling by an amount set by the effective window.

### Usual mistakes
- Starting the moments at 0 instead of at the first observation. The weights then sum to \(1 - (1-w)^n\) rather
  than 1, so the early variances are biased toward zero and every answer differs from the convention used here.
- Subtracting means. Here the model is deliberately through the origin.
- Storing the history "to be safe": that is \(O(n)\) memory and defeats the point.
- Computing \(1 - \rho^2\) when \(\rho\) is undefined (zero \(\text{var}_y\)).

### Follow-ups an interviewer asks next
- When is the zero-mean assumption fine? (High- and medium-frequency returns: the mean is tiny next to the
  standard deviation and estimating it adds noise. It is wrong for prices, levels or drifting signals; there, track
  EMAs of \(x\) and \(y\) too and subtract.)
- How does this differ from a rolling-window regression? (Same weighted least squares with a rectangular kernel.
  The rolling version needs the whole window stored and jumps when an outlier drops out; the EMA version forgets
  smoothly.)
- How do you choose the weight? (Bias against variance: fast enough to follow a drifting \(\beta\), slow enough to
  average the noise. Tune it out of sample.)
- How would you extend it to several regressors? (Keep an EMA of \(xx^\top\) and of \(xy\), or use recursive least
  squares with a forgetting factor.)
