### The idea
When two series are unrelated, their sample correlation is not zero; it is noise with standard deviation of
about \(1/\sqrt n\). Fisher's transformation turns that noise into something close to a normal with a known
standard deviation even for small \(n\), so the significance bar has a closed form.

### Derivation
\(\operatorname{atanh}(r) \approx N\big(\operatorname{atanh}(\rho),\ 1/(n - 3)\big)\). Under \(\rho = 0\), \(r\) is
significant at \(z\) when

$$|\operatorname{atanh}(r)| \ \ge\ \frac{z}{\sqrt{n - 3}} \quad\Longleftrightarrow\quad |r| \ \ge\ \tanh\!\Big(\frac{z}{\sqrt{n - 3}}\Big).$$

Solving the same inequality for \(n\): \(n \ge 3 + \big(z/\operatorname{atanh}|r|\big)^2\), rounded up, and at
least 4.

**t-statistic.** The regression slope is \(b = r\,s_y/s_x\) and the residual variance is
\((1 - r^2)\,S_{yy}/(n - 2)\), so

$$t = \frac{b}{\operatorname{se}(b)} = \frac{r\sqrt{n - 2}}{\sqrt{1 - r^2}}.$$

### Sanity checks
- For small \(r\), \(\tanh x \approx x\) and the bar is about \(z/\sqrt n\): "two over root \(n\)". At \(n = 100\) it
  is 0.2 (exactly 0.196); at \(n = 10\) it is 0.63; at \(n = 185\) it is 0.144.
- Confirming a correlation of 0.1 takes 385 observations, about a year and a half of daily data.
- The two tests agree closely: \(r = 0.6\) from 18 points has \(t = 3.0\) on 16 degrees of freedom
  (\(p \approx 0.008\)) and a Fisher z-score of 2.68 (\(p \approx 0.007\)).

### What this means when you screen many signals
At \(z = 1.96\) one unrelated signal in twenty clears the bar. Screen 200 and you expect 10 false discoveries,
and at least one is all but certain. With \(n = 250\) the single-test bar is 0.124, but the *largest* of 200
null correlations is typically about 0.18. To hold the chance of any false discovery at 5% you need
\(z \approx 3.66\) (Bonferroni), which raises the bar to 0.23. A backtest that reports only the winner has
quietly run the 200 tests.

### Usual mistakes
- Using \(z/\sqrt n\) at small \(n\), where the \(-3\) and the \(\tanh\) both matter.
- Forgetting the absolute value for negative \(r\), or rounding the sample size down.
- Counting overlapping or autocorrelated observations as independent. The effective \(n\) is much smaller.
- Confusing significant with large: with a million points, \(r = 0.002\) is significant.
- Reading the sample size of part (a) as the one you need to *detect* a true correlation \(\rho\). At that \(n\)
  the expected statistic sits exactly on the threshold, so a study that size finds the effect only about half
  the time (50% power). For power \(1 - \beta\) the expected \(\operatorname{atanh}(\rho)\sqrt{n-3}\) must clear
  \(z_{\alpha} + z_{\beta}\): \(n \approx 3 + \big((z_\alpha + z_\beta)/\operatorname{atanh}\rho\big)^2\), which for 80% power
  at the two-sided 5% level is about twice as many points.

### Follow-ups an interviewer asks next
- *Confidence interval for \(\rho\)?* \(\tanh\big(\operatorname{atanh}(r) \pm z/\sqrt{n - 3}\big)\).
- *Are two correlations different?* Compare the \(\operatorname{atanh}\) values; the difference has standard
  error \(\sqrt{1/(n_1 - 3) + 1/(n_2 - 3)}\).
- *Heavy tails or outliers?* The normal theory fails. Use a rank correlation or a permutation test.
- *How would you measure the spurious level directly?* Shuffle one series many times and record the largest
  \(|r|\) across your candidates each time. That distribution is the bar.
