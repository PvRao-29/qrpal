### The idea
The weight for period \(t\) is a decision, and a decision can only use what is known when it is made. So the
volatility estimate must come from returns that end at \(t - 1\). Everything else is bookkeeping: a warm-up, a
cap, and a window that may have no variation.

### Derivation
For \(t \ge m\) (the window length), with \(\bar r_t\) the mean of the \(m\) returns before \(t\):

$$s_t^2 = \frac{1}{m-1}\sum_{j=t-m}^{t-1} (r_j - \bar r_t)^2, \qquad v_t = s_t\sqrt{P}, \qquad w_t = \min\!\Big(\text{cap},\ \frac{\text{target}}{v_t}\Big), \qquad \tilde r_t = w_t\, r_t.$$

If volatility were constant and known, \(\tilde r_t\) would have annualised volatility exactly equal to the
target. In practice \(v_t\) is yesterday's estimate of today's risk, so the realised figure differs from the
target by however much volatility changed in between.

**Why the look-ahead version is smoother.** Put \(r_t\) inside its own window and a large \(|r_t|\) inflates
\(v_t\) on the very day it happens, so the weight is cut exactly when the shock arrives. With \(m\) returns in the
window, one huge return \(x\) alone gives \(s \approx |x|/\sqrt{m}\), so the scaled return can never exceed about
\(\text{target}\sqrt{m/P}\) in size. Every outlier is clipped by construction. In the two-shocks test that bound is
\(0.10 \times \sqrt{4/252} \approx 1.26\%\): the two 5% shocks show up as 1.2% moves, and the series realises 9.4%.
The honest version meets each shock with a weight of about 1.2, takes a 6.6% and a 5.5% hit, then cuts the weight
to 0.24 for four quiet days. It realises 38%, worse than the 28% of the unscaled series.

### Sanity checks
- The quiet-then-wild test is the case the method is built for. Once the wild regime is inside the window the
  weights fall from about 1.1 to about 0.22 and stay there, because the regime persists.
- Volatility targeting works only to the extent that volatility is **persistent**: yesterday's estimate must say
  something about today. It does nothing for an isolated jump, and it makes things worse if it cuts exposure
  after every jump while the market is already calm again.
- Without the cap, a very quiet window gives an enormous weight. Twenty quiet days are not evidence that
  leverage of 10 is safe.

### Usual mistakes
- A window that ends at \(t\) (`returns[t - window + 1 : t + 1]`), or the first weight at index `window - 1`.
- Scaling by a volatility estimated on the full sample: the same look-ahead, harder to see.
- Population standard deviation, forgetting \(\sqrt{P}\), or capping the volatility instead of the weight.
- Counting `None` as a zero return in the realised volatility, which pulls the figure down.
- Testing `sd == 0` in floating point: three copies of 0.1 have a computed standard deviation of about
  \(10^{-17}\), and the weight comes out as the cap instead of `None`.

### Follow-ups an interviewer asks next
- Does volatility targeting raise the Sharpe ratio? (Only if returns per unit of risk are higher in calm
  periods than in wild ones. Its reliable effect is on the tails: fewer very large losses.)
- Which estimator would you use instead of a flat window? (An exponentially weighted variance: it reacts faster
  and does not jump when a shock leaves the window.)
- What does the scaling cost? (Turnover: the weight changes every period. Trade only when it moves by more than
  a band.)
- The backtest's realised volatility is far above target. Why? (Fat tails and jumps, a window that is too long
  for how fast volatility moves, or a cap that never binds.)
