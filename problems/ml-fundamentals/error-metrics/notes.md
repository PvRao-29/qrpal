### The idea
A score is only meaningful next to a baseline. MSE and MAE are raw error sizes in the units of \(y\) (squared, or
not). \(R^2\) divides the model's squared error by the squared error of a constant forecast, so it reads as "the
share of the baseline's error that the model removed". Everything about \(R^2\) follows from which constant you
chose and whether the model was fitted on the same data.

### Derivation
The constant \(c\) minimising \(\sum_i (y_i - c)^2\) is the mean \(\bar y\) (set the derivative
\(-2\sum_i (y_i - c)\) to zero). So \(\mathrm{SST} = \sum_i (y_i - \bar y)^2\) is the smallest error any constant can
achieve on this sample, and

$$R^2 = 1 - \frac{\mathrm{SSE}}{\mathrm{SST}} \quad
\begin{cases} = 1 & \text{perfect} \\ = 0 & \text{as good as } \bar y \\ < 0 & \text{worse than } \bar y. \end{cases}$$

For any other constant \(b\), \(\sum_i (y_i - b)^2 = \mathrm{SST} + n(\bar y - b)^2 \ge \mathrm{SST}\). So

$$R^2_{\text{oos}} = 1 - \frac{\mathrm{SSE}}{\mathrm{SST} + n(\bar y - b)^2} \;\ge\; R^2 \quad \text{on the same data.}$$

**Why in-sample \(R^2\) cannot fall when a feature is added.** Least squares picks the coefficients with the
smallest SSE on the training data. The old fit is still available to the larger model (give the new feature a
coefficient of zero), so the minimum cannot rise. Out of sample nothing is being minimised: the new coefficient
was estimated with noise, and that noise is added to every forecast.

### Sanity checks
- Regress \(n\) outcomes on an intercept and \(p\) features of pure noise: the in-sample \(R^2\) averages
  \(p/(n-1)\), and the out-of-sample \(R^2\) against the training mean is about \(-p/n\). With 250 days and 25
  useless signals that is roughly \(+10\%\) in sample and \(-10\%\) out.
- A forecast with correlation \(\rho\) to the outcome has \(R^2 \le \rho^2\), with equality only when it is
  correctly scaled and centred. `[2, 4, 6]` against `[1, 2, 3]` has \(\rho = 1\) and \(R^2 = -6\).
- Daily stock returns: \(\rho = 0.05\) is a strong signal, and it is an \(R^2\) of 0.25%.
- The mean minimises squared error and the median minimises absolute error. One miss of 10 among four forecasts
  gives MAE 2.5 but MSE 25: squaring lets the worst point dominate.

### Usual mistakes
- Reporting the squared correlation as \(R^2\). They agree only for a least-squares fit with an intercept, scored
  on its own training data.
- Using the test-set mean as the out-of-sample baseline. That baseline was not available in advance, and it is
  the hardest constant to beat, so the model looks worse than it is.
- Believing \(R^2\) lies in \([0, 1]\), then clipping or "fixing" a negative value.
- Comparing \(R^2\) across targets with different amounts of noise. It measures the model and the problem together.

### Follow-ups an interviewer asks next
- What does adjusted \(R^2\) do? (It replaces SSE and SST by \(\mathrm{SSE}/(n-p-1)\) and \(\mathrm{SST}/(n-1)\). A
  new feature then raises it only if its \(|t|\) exceeds 1. It is still an in-sample number.)
- Why is zero a sensible benchmark for returns? (The mean return is tiny next to its noise, so the historical
  mean is itself a poor forecast, and zero is hard to beat.)
- Which score would you train on if the data have fat tails? (Absolute or Huber loss, or squared loss after
  trimming the outcomes: squared loss lets a few extreme days set the fit.)
- What Sharpe ratio does a small \(R^2\) buy? (For one bet per period sized by the forecast, roughly
  \(\sqrt{R^2}\) per period, so \(R^2 = 0.25\%\) daily is about \(0.05\sqrt{252} \approx 0.8\) a year before costs.)
