### The idea
The OU transition over a step \(\Delta t\) is linear in the starting value with Gaussian noise, so the sampled series
is an AR(1) with \(\phi = e^{-\kappa\Delta t}\) and \(c = \mu(1 - \phi)\). Fit the AR(1), then invert the map. The
half-life in periods is the AR(1) one, \(\ln 2/(-\ln\phi)\); multiply by \(\Delta t\) to get calendar time.

### Derivation
- Solve the SDE: \(X_{t+\Delta t} = \mu + (X_t - \mu)e^{-\kappa\Delta t} + \int_t^{t+\Delta t} \sigma e^{-\kappa(t+\Delta t-s)}dW_s\).
- Match: \(\phi = e^{-\kappa\Delta t}\), so \(\kappa = -\ln\hat\phi/\Delta t\); \(c = \mu(1 - \phi)\), so \(\mu = \hat c/(1 - \hat\phi)\).
- Half-life: \(e^{-\kappa h} = 1/2\), \(h = \ln 2/\kappa\).
- Shortcut: regressing \(\Delta x_t = x_t - x_{t-1}\) on \(x_{t-1}\) only subtracts the regressor from the response,
  so \(\hat\lambda = \hat\phi - 1\) exactly. Its half-life is \(\Delta t\ln 2/(1 - \hat\phi)\), and since
  \(-\ln\phi = (1-\phi) + (1-\phi)^2/2 + \dots > 1 - \phi\), it is always longer than the exact one, by the factor
  \(-\ln\phi/(1 - \phi)\).

### Sanity checks
- \(\phi = 0.5\): exact half-life 1 period, shortcut \(2\ln 2 = 1.39\) periods.
- \(\phi = 0.99\): exact 68.97 periods, shortcut 69.31: near 1 the two agree to about \((1-\phi)/2\).
- A daily \(\kappa\) of 12 per year means \(\phi = e^{-12/252} \approx 0.953\) and a half-life of about 0.058 years,
  14.6 trading days.

### Usual mistakes
- Reporting \(\kappa\) in "per period" when the question asked per year (or the reverse).
- Using the shortcut on a series that flips sign each step: \(\hat\phi < 0\) gives \(\hat\lambda < -1\) and a short,
  positive "half-life", for a process the OU model cannot produce.
- Trusting the half-life of a short sample: \(\hat\phi\) is biased down by about \((1 + 3\phi)/n\), so the half-life
  is biased short; and without a unit-root test (see "Engle and Granger") it may not exist at all.

### Follow-ups an interviewer asks next
- *What is \(\sigma\)?* From the residual variance \(s^2\): \(\sigma^2 = 2\kappa s^2/(1 - \phi^2)\) (see "OU by Maximum
  Likelihood").
- *What happens to \(\hat\phi\) if you sample half as often?* It becomes about \(\phi^2\), and \(\kappa\) estimated
  with the right \(\Delta t\) stays about the same: the exact map is consistent across frequencies, the Euler
  shortcut is not.
- *How long should a backtest be for this pair?* Many half-lives: with \(h\) = 60 days and two years of data you have
  seen fewer than ten independent reversions.
