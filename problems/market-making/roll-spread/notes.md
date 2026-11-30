### The idea
Two consecutive price changes share one trade, and it enters them with opposite signs: \(d_{t-1}\) ends at
\(p_{t-1}\) and \(d_t\) starts from it. If that trade was at the ask, the move into it was up or flat and the
move out of it is down or flat. That shared term is the whole effect.

### Derivation
\(p_t = m + \tfrac{s}{2}q_t\) with \(q_t = \pm 1\) independent, so \(\mathrm{Var}(q_t) = 1\) and
\(d_t = \tfrac{s}{2}(q_t - q_{t-1})\). Then

$$\mathrm{Cov}(d_t, d_{t-1}) = \tfrac{s^2}{4}\,\mathrm{Cov}(q_t - q_{t-1},\; q_{t-1} - q_{t-2})
= -\tfrac{s^2}{4}\,\mathrm{Var}(q_{t-1}) = -\tfrac{s^2}{4},$$

and inverting gives \(s = 2\sqrt{-\gamma}\). Also \(\mathrm{Var}(d_t) = \tfrac{s^2}{4}\cdot 2 = \tfrac{s^2}{2}\).

With a moving mid, \(d_t = u_t + \tfrac{s}{2}(q_t - q_{t-1})\). The innovations are uncorrelated with
everything else, so the covariance is still \(-s^2/4\) while the variance becomes \(\sigma^2 + s^2/2\):

$$\rho = \frac{-s^2/4}{\sigma^2 + s^2/2} = -\frac{s^2}{4\sigma^2 + 2s^2}.$$

### Sanity checks
- Pure bounce: \(\rho = -\tfrac12\) for any spread. No spread: \(\rho = 0\), a random walk.
- Changes two or more apart share no trade, so their covariance is 0.
- A perfectly alternating tape has \(\hat\gamma = -s^2\) and reads as \(2s\). The model's \(-s^2/4\) averages
  over all side patterns, and only some of them reverse.
- The plain average of \(d_t d_{t-1}\) is exactly unbiased for \(-s^2/4\). The spread estimate itself is not
  (it is a square root), and on short samples \(\hat\gamma\) is often positive.

### Usual mistakes
- \(s = \sqrt{-\gamma}\): forgetting that each trade is only half a spread from the mid.
- Demeaning, or a different denominator. Reasonable in practice, but not the estimator specified here.
- Returning a number, or crashing, when \(\hat\gamma \ge 0\).

### Follow-ups an interviewer asks next
- **Why does realised variance explode at fine sampling?** Every observed change carries noise variance
  \(s^2/2\) that does not shrink with the interval, so summing \(n\) squared changes gives the true variance
  plus \(n s^2/2\). Hence mid prices, sparser sampling, or noise-robust estimators.
- **What if buys tend to follow buys?** With sign autocorrelation \(\varphi\) the covariance is
  \(-\tfrac{s^2}{4}(1-\varphi)^2\): persistent order flow hides the spread, alternation exaggerates it.
- **Where is this used?** As an effective-spread estimate when you only have trade prices, and as a warning
  that short-horizon mean reversion in trade prices may be nothing but bounce.
