### The idea
For jointly normal variables, conditioning on \(X\) leaves \(Y\) normal with a variance that does not depend on the
value of \(X\). Differential entropy of a normal depends only on its variance, so the mutual information is half the
log of a variance ratio: how many times the uncertainty about \(Y\) shrinks once \(X\) is known.

### Derivation
\(h(N(\mu, \sigma^2)) = \tfrac12 \log_2(2\pi e \sigma^2)\). With \(I = h(Y) - h(Y \mid X)\):

$$I(X;Y) = \tfrac12 \log_2 \frac{\operatorname{Var} Y}{\operatorname{Var}(Y \mid X)}.$$

- **Correlation \(\rho\):** \(\operatorname{Var}(Y \mid X) = (1 - \rho^2)\operatorname{Var} Y\), so \(I = -\tfrac12 \log_2(1 - \rho^2)\).
  Means and variances drop out: \(I\) is invariant to rescaling either variable.
- **Signal plus noise:** \(\operatorname{Var} Y = s + n\), \(\operatorname{Var}(Y \mid X) = n\), so \(I = \tfrac12 \log_2(1 + s/n)\). Same
  thing with \(\rho^2 = s/(s + n)\), the \(R^2\) of regressing \(Y\) on \(X\).
- **Vectors:** \(I = \tfrac12 \log_2 \dfrac{\det\Sigma_{XX}\,\det\Sigma_{YY}}{\det\Sigma}\), since \(\det\Sigma = \det\Sigma_{XX}\det(\Sigma_{YY} - \Sigma_{YX}\Sigma_{XX}^{-1}\Sigma_{XY})\) and the
  Schur complement is the conditional covariance. Compute log determinants from a Cholesky factor.

**Numerics.** For small \(\rho\), \(1 - \rho^2\) rounds to 1: use \(-\tfrac12\operatorname{log1p}(-\rho^2)\). For \(|\rho|\) near 1,
\((1 - |\rho|)(1 + |\rho|)\) is safe (here \(1 - \rho^2\) happens to be computed accurately too, because \(\rho\) is a
double near 1, but do not count on it for values computed from data).

### Sanity checks
- \(\rho = 0.6\): \(1 - \rho^2 = 0.64\), \(I = \log_2 1.25 = 0.32\) bits. One bit needs \(\rho = \sqrt3/2 \approx 0.866\).
- Small \(\rho\): \(I \approx \rho^2 / (2\ln 2) = 0.72\rho^2\) bits. An IC of 0.05 carries 0.0018 bits per forecast: a
  thousand forecasts carry under two bits in total, which is why such signals need long samples to confirm.
- Signal-to-noise ratio 3 gives one bit, 15 gives two bits: each extra bit costs a factor of about 4 in
  signal-to-noise, i.e. halving the noise standard deviation.
- Two independent noisy looks: the precisions add, \(1 + s/n_1 + s/n_2\) inside the log, so information is not
  additive in bits.

### Usual mistakes
- \(-\log_2(1 - \rho^2)\) without the \(\tfrac12\), or natural logs when bits were asked for (a factor 1.4427).
- Writing \(I = \tfrac12\log_2(s/n)\): negative for weak signals, and wrong for all of them.
- Expecting \(I\) to be additive over two observations of the same signal.
- Using the formula for non-Gaussian data. It is exact only for jointly normal variables: two \(\pm 1\) variables
  with correlation 0.6 share \(1 - H_2(0.8) = 0.28\) bits, not 0.32, and variables with zero correlation can share
  a lot of information that the formula never sees.

### Follow-ups an interviewer asks next
- *Is Gaussian noise the best or the worst case?* For a Gaussian signal and a given noise variance, Gaussian noise
  is the worst: among noises of that variance it has the largest entropy, and it minimises \(I(X; X + N)\).
- *What is the capacity of a channel \(Y = X + N\) with power limit \(s\) and Gaussian noise?* Exactly
  \(\tfrac12\log_2(1 + s/n)\) bits per use, attained by a Gaussian input.
- *How do you estimate MI from data?* Rank-transform to normal scores and use the Gaussian formula as a quick
  bound, or a nearest-neighbour estimator; binning estimators are biased upward (see the plug-in problem).
