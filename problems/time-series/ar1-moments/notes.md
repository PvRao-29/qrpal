### The idea
In the stationary regime \(Y_t\) and \(Y_{t-1}\) have the same distribution. So take the mean, then the variance, of
both sides of \(Y_t = c + \phi Y_{t-1} + \varepsilon_t\): the same unknown appears on the left and on the right, and
you solve one linear equation each time.

### Derivation
**Mean.** \(\mu = c + \phi\mu\), so \(\mu = \dfrac{c}{1-\phi}\).

**Variance.** \(\varepsilon_t\) is independent of \(Y_{t-1}\), so variances add: \(v = \phi^2 v + \sigma^2\) and

$$v = \frac{\sigma^2}{1-\phi^2}.$$

**Autocorrelation.** Write \(y_t = Y_t - \mu\), so \(y_t = \phi\,y_{t-1} + \varepsilon_t\). Multiply by \(y_{t-h}\)
and take expectations; the shock is independent of the past, so \(\gamma_h = \phi\,\gamma_{h-1} = \phi^h v\) and
\(\rho_h = \phi^h\).

**Why \(|\phi| < 1\).** Unrolling gives \(y_t = \sum_{k \ge 0} \phi^k \varepsilon_{t-k}\), whose variance
\(\sigma^2\sum \phi^{2k}\) is finite only then.

**Half-life.** \(E[y_{t+h} \mid y_t] = \phi^h y_t\). Setting \(\phi^h = \tfrac12\) gives \(h = \dfrac{\ln 2}{-\ln\phi}\).

**Forecast.** Iterate the recursion with future shocks at their mean:

$$E[Y_{t+h} \mid Y_t = y] = \phi^h y + c\,(1 + \phi + \dots + \phi^{h-1}) = \phi^h y + c\,\frac{1-\phi^h}{1-\phi},$$

which for \(|\phi| < 1\) is \(\mu + \phi^h(y - \mu)\). At \(\phi = 1\) the sum is just \(h\): \(y + c\,h\).

### Sanity checks
- \(\phi = 0\): white noise around \(c\) with variance \(\sigma^2\). As \(\phi \to 1\) the mean and variance blow up.
- \(\phi = 0.9\) inflates the variance by \(1/0.19 \approx 5.3\) and has a half-life of about 6.6 steps;
  \(\phi = 0.99\) gives about 69 steps (\(\approx \ln 2/(1-\phi)\) when \(\phi\) is near 1).
- The forecast's error variance is \(\sigma^2(1-\phi^{2h})/(1-\phi^2)\): it rises from \(\sigma^2\) to the
  unconditional variance.

### Usual mistakes
- Writing the variance as \(\sigma^2/(1-\phi)\): the coefficient gets squared.
- Returning \(|\phi|^h\). With \(\phi < 0\) the autocorrelation alternates in sign.
- Forgetting the intercept in the forecast (\(\phi^h y\) alone), or dividing by \(1 - \phi\) when \(\phi = 1\).
- Calling \(c\) the mean. The mean is \(c/(1-\phi)\).

### Follow-ups an interviewer asks next
- What if \(\phi = 1\)? (A random walk: variance grows like \(t\sigma^2\), shocks are permanent, no mean to revert to.)
- What is the continuous-time analogue? (Ornstein-Uhlenbeck, \(dX = \kappa(\theta - X)\,dt + s\,dW\), with
  \(\phi = e^{-\kappa\,\Delta t}\) and half-life \(\ln 2/\kappa\).)
- What does an MA(1) look like instead? (Autocorrelation \(\theta/(1+\theta^2)\) at lag 1 and zero beyond: a cut-off
  rather than geometric decay.)
- How does the partial autocorrelation of an AR(1) behave? (\(\phi\) at lag 1, zero afterwards.)
