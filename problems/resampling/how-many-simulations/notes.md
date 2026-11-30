### The idea
A Monte Carlo estimate is a sample mean, so its error is a standard error: \(\sqrt{V/n}\) for per-path variance
\(V\). Every sizing question is the same inequality, \(z\sqrt{V/n} \le \varepsilon\), solved for \(n\). The work is in
knowing \(V\): \(p(1-p)\) for a hit probability, and \(\sigma_1^2 + \sigma_2^2 - 2\rho\sigma_1\sigma_2\) for a difference
of two estimates on the same paths.

### Derivation
$$n = \left\lceil \frac{z^2 V}{\varepsilon^2} \right\rceil, \qquad \text{at least } 1.$$

- Absolute error on a probability: \(V = p(1-p) \le \tfrac14\), so \(n \le z^2/(4\varepsilon^2)\) whatever \(p\) is.
- Relative error: \(\varepsilon = \text{rel}\cdot p\), so \(n = z^2(1-p)/(p\,\text{rel}^2)\). The expected number of hits,
  \(np \approx z^2/\text{rel}^2\), is what is fixed: about 400 hits for 10% at \(z = 2\), however rare the event.
- Difference of two estimates: independent random numbers give \(V = \sigma_1^2 + \sigma_2^2\); common random numbers
  give \(V = \sigma_1^2 + \sigma_2^2 - 2\rho\sigma_1\sigma_2 = (\sigma_1 - \sigma_2)^2 + 2(1-\rho)\sigma_1\sigma_2\). With
  \(\sigma_1 = \sigma_2\) the ratio of the two path counts is \(1/(1 - \rho)\): ten times fewer paths at \(\rho = 0.9\).

### Sanity checks
- Half the error costs four times the paths; one more decimal digit costs a hundred times.
- Fair coin to \(\pm 1\%\) at \(z = 2\): \(4 \times 0.25 / 10^{-4} = 10{,}000\) flips.
- A 1-in-a-million event to 10% at \(z = 2\): about 400 million paths. That is why rare-event problems use
  importance sampling.

### Usual mistakes
- Using \(\hat p(1-\hat p)\) from a pilot run as if it were exact, or using \(\tfrac14\) when \(p\) is tiny (hugely
  over-sizing an absolute target, and meaningless for a relative one).
- Rounding \(z^2V/\varepsilon^2\) to the nearest integer instead of up.
- Assuming common random numbers always help. They do only when the two payoffs are positively correlated on
  a path; with \(\rho < 0\) they make things worse.
- Forgetting that the error bar is only as good as the normal approximation: with \(np\) below about 10 hits the
  binomial is far from normal.

### Follow-ups an interviewer asks next
- *How do you reduce \(V\) instead of raising \(n\)?* Antithetic paths, control variates (subtract a correlated
  quantity with a known mean: \(V\) falls by the factor \(1 - \rho^2\)), stratification, importance sampling.
- *What if paths are correlated (a long chain, MCMC)?* Replace \(n\) by the effective sample size,
  \(n/(1 + 2\sum_k \rho_k)\).
- *What is the error of a simulated 99% VaR?* A quantile's standard error is \(\sqrt{q(1-q)/n}/f(\text{VaR})\): the
  same binomial count, divided by the density at the quantile.
- *Quasi-Monte Carlo?* Low-discrepancy points can reach error near \(1/n\) for smooth integrands in modest
  dimension, but there is no easy error bar; randomise them to get one.
