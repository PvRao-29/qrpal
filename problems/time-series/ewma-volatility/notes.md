### The idea
With a zero mean, a variance is just an average of squared returns, so an EMA of \(r^2\) is an online variance
forecast. GARCH(1,1) adds a constant \(\omega\), and taking expectations of its recursion shows that the
**expected** variance follows an AR(1): it decays toward a long-run level at rate \(\alpha + \beta\). Everything
in the follow-up is the AR(1) forecast from "AR(1) Moments", applied to variance.

### Derivation
**EWMA weights.** Unrolling \(\sigma^2_t = \lambda\sigma^2_{t-1} + (1-\lambda)r_{t-1}^2\):

$$\sigma^2_t = \lambda^t\,\text{init} + (1-\lambda)\sum_{k=0}^{t-1}\lambda^k\,r_{t-1-k}^2 .$$

Weights halve every \(\ln 2/(-\ln\lambda)\) periods: 11.2 days for RiskMetrics' daily \(\lambda = 0.94\).

**Long-run variance.** In the stationary regime \(E[r_t^2] = E[\sigma^2_t] = V\) for every \(t\), and
\(E[r_{t-1}^2] = E[\sigma^2_{t-1}]\) because \(z\) has variance 1. So \(V = \omega + (\alpha + \beta)V\):

$$V = \frac{\omega}{1 - \alpha - \beta}, \qquad \text{only if } \alpha + \beta < 1 .$$

**Forecast.** For \(j \ge 1\), \(E_t[r^2_{t+j}] = E_t[\sigma^2_{t+j}]\), so with \(p = \alpha + \beta\),
\(E_t[\sigma^2_{t+j+1}] = \omega + p\,E_t[\sigma^2_{t+j}]\). Starting from \(\sigma^2_{t+1}\) and applying this
\(h - 1\) times:

$$E_t[\sigma^2_{t+h}] = V + p^{\,h-1}\,(\sigma^2_{t+1} - V) \quad (p \ne 1), \qquad \sigma^2_{t+1} + (h-1)\,\omega \quad (p = 1).$$

The EWMA is the case \(\omega = 0\), \(p = 1\): its forecast is the same at every horizon.

### Sanity checks
- Worked example: \(V = 0.2/0.2 = 1\), \(p = 0.8\), from 3: \(1 + 0.64 \cdot 2 = 2.28\) at \(h = 3\).
- Typical daily equity fits have \(\alpha + \beta \approx 0.98\): a volatility shock's half-life is
  \(\ln 2/(-\ln 0.98) \approx 34\) days.
- The flat EWMA term structure is what makes \(\sqrt{252}\) annualisation consistent with it. Under GARCH the
  \(h\)-day variance is the **sum** of the forecasts, which is below \(h\,\sigma^2_{t+1}\) after a shock and above it
  in a calm spell.

### Usual mistakes
- Putting \(r_t\) into the forecast for \(r_t\). Standardised returns \(r_t/\sigma_t\) then look far too tame and
  every risk number in the backtest is optimistic.
- Exponent \(h\) instead of \(h - 1\): the first step ahead is already known.
- \(V = \omega/(1-\beta)\), or returning `None` from the forecast when \(\alpha + \beta \ge 1\) (it still exists; it
  just has no level to revert to).
- Annualising with \(252\,\sigma\) instead of \(\sqrt{252}\,\sigma\).

### Follow-ups an interviewer asks next
- How are \(\omega, \alpha, \beta\) estimated? (Maximum likelihood: maximise
  \(-\tfrac12\sum_t[\ln(2\pi\sigma^2_t) + r_t^2/\sigma^2_t]\), the same one-step-ahead decomposition as the Kalman
  likelihood.)
- What does \(\alpha\) versus \(\beta\) control? (\(\alpha\): reaction to the latest shock; \(\beta\): memory. Their
  sum sets persistence.)
- Why are EWMA-standardised returns useful? (They are close to unit variance, so signals and positions sized on
  them are comparable across calm and stormy periods.)
- Bad news raises volatility more than good news: how do you model it? (An asymmetric term such as GJR-GARCH,
  \(\gamma\,r_{t-1}^2\,\mathbb{1}[r_{t-1} < 0]\).)
