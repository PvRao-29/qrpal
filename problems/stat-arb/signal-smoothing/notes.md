### The idea
An EMA of an AR(1) is a weighted sum of current and past values whose covariances are geometric series. The IC
retained is just \(\mathrm{corr}(e_t, s_t)\), because only \(s_t\) predicts \(r_{t+1}\). Turnover of a standardised
position is \(\sqrt{2(1 - \text{autocorrelation})}\), so everything follows from the smoothed signal's variance,
its covariance with \(s_t\), and its lag-one autocorrelation.

### Derivation
- \(e_t = (1-\lambda)\sum_{k\ge0}\lambda^ks_{t-k}\). \(\mathrm{Cov}(e_t, s_t) = (1-\lambda)\sum_k(\lambda\rho)^k = \frac{1-\lambda}{1-\lambda\rho}\).
- Variance from the recursion: \(V = \lambda^2V + 2\lambda(1-\lambda)\mathrm{Cov}(e_{t-1}, s_t) + (1-\lambda)^2\), with
  \(\mathrm{Cov}(e_{t-1}, s_t) = \rho\frac{1-\lambda}{1-\lambda\rho}\), giving \(V = \frac{(1-\lambda)(1+\lambda\rho)}{(1+\lambda)(1-\lambda\rho)}\).
- IC retained: \(\frac{\mathrm{Cov}(e,s)}{\sqrt V} = \sqrt{\frac{1-\lambda^2}{1-\lambda^2\rho^2}}\).
- Autocorrelation: \(\mathrm{Cov}(e_t, e_{t-1}) = \lambda V + (1-\lambda)\rho\frac{1-\lambda}{1-\lambda\rho}\), so
  \(\rho_e = \frac{\lambda + \rho}{1 + \lambda\rho}\) (the "velocity addition" of the two persistences).
- Turnover ratio: \(\sqrt{\frac{1 - \rho_e}{1 - \rho}} = \sqrt{\frac{1-\lambda}{1+\lambda\rho}}\). Inverting:
  \(\lambda = \frac{1 - q^2}{1 + \rho q^2}\) for a target ratio \(q \le 1\).

### Sanity checks
- \(\lambda = 0\): nothing changes. \(\rho = 0\) (white noise): IC kept \(\sqrt{1-\lambda^2}\), turnover ratio
  \(\sqrt{1 - \lambda}\): halving turnover (\(\lambda = 0.75\)) keeps only 66% of the IC.
- \(\rho = 0.9\), \(\lambda = 0.8\): keeps 86% of the IC for a third of the turnover.
- As \(\rho \to 1\) the IC kept tends to 1 for any fixed \(\lambda\): a persistent signal can be smoothed almost for free.

### Usual mistakes
- Measuring turnover on the unstandardised EMA: its variance shrinks, so it looks cheaper than it is.
- Assuming the EMA's IC is the raw IC times something like \(1 - \lambda\) (that is the weight on today, not the
  correlation).
- Forgetting that smoothing also shifts the signal's horizon: the smoothed signal's IC against returns further
  ahead decays more slowly.

### Follow-ups an interviewer asks next
- *How do you pick \(\lambda\)?* Maximise IC retained times the gross alpha scale minus cost times turnover; with
  these closed forms it is a one-dimensional optimisation.
- *Is an EMA the best linear smoother?* For this objective (IC versus a turnover penalty) the optimal filter is
  generally not an EMA, but an EMA of the target position is a good and common approximation (partial trading to
  target).
- *What if the signal is a sum of a fast and a slow AR(1)?* Smoothing kills the fast part's IC first: the same
  formulas, applied to each component.
