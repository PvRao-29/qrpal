### The idea
Under the alternative the z-statistic is not centred at 0 but at \(d = \delta\sqrt n/\sigma\), still with unit
variance. Power is the probability that this shifted normal lands beyond \(\pm z_{1-\alpha/2}\). Sample size is the
inverse question: how far must the centre \(d\) move so that the chosen fraction \(1 - \beta\) of its mass clears the
critical value? The centre has to clear it by \(z_{1-\beta}\) standard deviations, which is where the familiar
\((z_{1-\alpha/2} + z_{1-\beta})^2\) comes from.

### Derivation
Reject when \(|Z| \ge z\), \(z = z_{1-\alpha/2}\). With \(Z \sim N(d, 1)\):

$$\text{power}(n) = P(Z \ge z) + P(Z \le -z) = \Phi(d - z) + \Phi(-d - z).$$

Dropping the far tail, power \(\ge 1 - \beta\) needs \(d - z \ge z_{1-\beta}\), so

$$n \approx \Big(\frac{(z_{1-\alpha/2} + z_{1-\beta})\,\sigma}{\delta}\Big)^2.$$

That \(n\) always reaches the target (the far tail only adds), and the exact smallest \(n\) is at most it. They differ
when the target is close to \(\alpha\) (the far tail is a large share of the power) or when \(n\) is so large that a
far tail of \(10^{-6}\) is worth thousands of observations. Two groups of \(n\): \(\mathrm{Var}(\bar x_1 - \bar x_2) = 2\sigma^2/n\),
so every \(n\) doubles.

**Significance is not power.** If you choose \(n\) so that the *expected* effect would be exactly significant,
\(d = z\), then \(Z \sim N(z, 1)\) lands above \(z\) half the time: power is 50% (plus a negligible far tail).
To get 80% the expected statistic must sit \(0.84\) standard errors beyond the critical value.

### Sanity checks
- \(\alpha = 5\%\), power 80%: \((1.96 + 0.84)^2 = 7.85\), so \(n \approx 7.85(\sigma/\delta)^2\): 32 for half a standard
  deviation, 785 for a tenth. Power 90%: \((1.96 + 1.28)^2 = 10.5\).
- Halving the effect quadruples \(n\). A daily edge of 0.02 standard deviations at 80% power needs about 20,000
  days: about 78 years of daily data.
- \(\delta = 0\): power is \(\alpha\), whatever \(n\).

### Usual mistakes
- Using \(z_{1-\alpha}\) (one-sided) for a two-sided test, or \(z_{1-\beta/2}\).
- Choosing \(n\) so that the expected effect is "significant" and believing that gives 80% power (it gives 50%).
- Forgetting the factor 2 (and the two groups) for a difference of two means.
- Rounding \(n\) down.
- Computing \(z_{1-\alpha/2}\) as `inv_cdf(1 - alpha / 2)` for tiny \(\alpha\): the subtraction rounds away most of
  \(\alpha/2\). Use `-inv_cdf(alpha / 2)`.

### Follow-ups an interviewer asks next
- *What if \(\sigma\) is estimated?* Use the noncentral t; for small \(n\) you need a few more observations.
- *What is the minimum detectable effect at fixed \(n\)?* \(\delta = (z_{1-\alpha/2} + z_{1-\beta})\sigma/\sqrt n\): the
  same identity solved for \(\delta\).
- *Unequal allocation?* With \(n_1 = kn_2\) the variance is \(\sigma^2(1/n_1 + 1/n_2)\); equal groups minimise the
  total for a fixed variance.
- *How does peeking change this?* Each look spends part of \(\alpha\); a group-sequential design needs a slightly
  larger maximum \(n\) for the same power.
