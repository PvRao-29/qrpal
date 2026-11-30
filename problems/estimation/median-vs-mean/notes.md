### The idea
The sample median is a sample quantile, and a quantile's error is a counting error turned into a distance. The
number of observations below the true median \(m\) is Binomial\((n, \tfrac12)\), so it fluctuates by
\(\sqrt{n/4}\); to move that count by one you must move the cut-off by about \(1/(nf(m))\). Hence
\(\mathrm{sd}(\text{median}) \approx 1/(2\sqrt n f(m))\). The mean's error depends on the variance instead. Which is
better depends on whether the density has a high peak (median wins) or thin tails (mean wins).

### Derivation
\(\mathrm{Var}(\bar x) = \sigma^2/n\) and \(\mathrm{Var}(\text{median}) \approx 1/(4nf(m)^2)\), so

$$\mathrm{ARE}(\text{median} : \text{mean}) = \frac{\mathrm{Var}(\bar x)}{\mathrm{Var}(\text{median})} = 4f(m)^2\sigma^2,$$

the ratio of sample sizes the two need for the same precision.

- **Normal:** \(f(0) = 1/\sqrt{2\pi}\), so \(\mathrm{ARE} = 2/\pi \approx 0.637\).
- **Contaminated normal** \((1-\varepsilon)N(0,1) + \varepsilon N(0,k^2)\): \(f(0) = \big((1-\varepsilon) + \varepsilon/k\big)/\sqrt{2\pi}\),
  \(\sigma^2 = (1-\varepsilon) + \varepsilon k^2\), so \(\mathrm{ARE} = \tfrac2\pi\big((1-\varepsilon) + \tfrac\varepsilon k\big)^2\big((1-\varepsilon) + \varepsilon k^2\big)\).
  The contamination barely moves the peak but inflates the variance by \(\varepsilon k^2\).
- **Student \(t_\nu\):** \(f(0) = \Gamma(\frac{\nu+1}2)/(\sqrt{\nu\pi}\,\Gamma(\frac\nu2))\), \(\sigma^2 = \nu/(\nu - 2)\), so
  \(\mathrm{ARE} = 4G^2/(\pi(\nu - 2))\) with \(G = \Gamma(\frac{\nu+1}2)/\Gamma(\frac\nu2)\). For large \(\nu\),
  \(\log G\) must come from Stirling's series: \(\log G = \tfrac12\log x - \tfrac1{8x} + \dots\) with \(x = \nu/2\).

**Break-even.** \(g(\varepsilon) = \mathrm{ARE}\cdot\pi/2\) is a cubic with \(g(0) = g(1) = 1\) and one maximum in
between (at the root of a linear factor of \(g'\)). Solve \(g = \pi/2\) on the rising side.

### Sanity checks
- \(t_3\): \(16/\pi^2 = 1.62\); \(t_4\): \(9/8\); \(t_5\): \(0.96\). The median overtakes the mean below about 4.7 degrees
  of freedom, and \(\mathrm{ARE} \to 2/\pi\) as \(\nu \to \infty\).
- 10% contamination at three times the width is almost exactly the break-even (0.998); the crossing is at
  \(\varepsilon \approx 0.1006\). At twice the width the median never catches up.
- Contamination by a narrow spike (\(k < 1\)) helps the median too: it raises \(f(0)\).

### Usual mistakes
- Inverting the ratio (\(\pi/2\) instead of \(2/\pi\)), or using \(f(m)\) instead of \(f(m)^2\).
- Using the mixture's component standard deviations instead of its variance \((1-\varepsilon) + \varepsilon k^2\).
- Subtracting two `lgamma` values near \(10^{8}\): eight digits disappear.
- Saying the mean is "inefficient" for the \(t_2\) or Cauchy: it has infinite variance, so the efficiency of the
  median relative to it is infinite.

### Follow-ups an interviewer asks next
- *Is there something better than both?* Trimmed means and Huber's M-estimator keep most of the mean's efficiency
  at the normal (about 95%) while resisting outliers; the Hodges-Lehmann estimator has ARE \(3/\pi \approx 0.955\)
  at the normal and never less than 0.864 against the mean.
- *Why do returns make this practical?* Daily returns behave like a \(t\) with 3 to 5 degrees of freedom, right in
  the region where robust location estimates win.
- *What about estimating scale?* The same game: the MAD versus the standard deviation has ARE about 0.37 at the
  normal, much better under heavy tails.
- *What is the finite-sample variance of the median?* Integrate against the order-statistic density
  \(\propto F^m(1-F)^m f\) for \(n = 2m + 1\); it approaches \(1/(4nf^2)\).
