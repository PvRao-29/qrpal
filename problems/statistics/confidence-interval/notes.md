### The idea
The mean of \(n\) independent observations is approximately normal around the true mean, with standard
deviation \(\sigma/\sqrt n\) (the central limit theorem). Replace the unknown \(\sigma\) by the sample standard
deviation and you can say how far the truth plausibly sits from the sample mean.

### Derivation
With \(\bar x = \frac1n\sum x_i\) and \(s^2 = \frac{1}{n-1}\sum (x_i - \bar x)^2\) (the \(n-1\) makes \(s^2\)
unbiased for \(\sigma^2\)),

$$\frac{\bar x - \mu}{s/\sqrt n} \approx N(0, 1) \quad\Longrightarrow\quad \mu \in \Big[\bar x - z\,\frac{s}{\sqrt n},\ \ \bar x + z\,\frac{s}{\sqrt n}\Big].$$

**Flips.** Under a fair coin the heads fraction has standard error \(0.5/\sqrt n\). Requiring
\(|p - 0.5| \ge z \cdot 0.5/\sqrt n\) and solving for \(n\):

$$n \ \ge\ \frac{z^2}{4\,(p - 0.5)^2} = \Big(\frac{z}{2p - 1}\Big)^2, \quad\text{rounded up.}$$

**Two samples.** The two means are independent, so their variances add:

$$t = \frac{\bar a - \bar b}{\sqrt{s_a^2/n_a + s_b^2/n_b}}.$$

### Sanity checks
- Commutes: \(s^2/n = 107.5/5 = 21.5\), standard error 4.64, interval \(27 \pm 1.96 \times 4.64\).
- Four times the data halves the width.
- A 51% coin needs \((2/0.02)^2 = 10{,}000\) flips. An edge of \(\epsilon\) costs \(z^2/(4\epsilon^2)\) trials:
  halve the edge, quadruple the sample.
- With equal sample sizes the pooled and unpooled t-statistics are the same number; they differ when the
  sizes do.

### Usual mistakes
- Dividing by \(n\) instead of \(n - 1\), or using \(s\) where \(s/\sqrt n\) belongs. The 44-minute "leave this
  early" cutoff uses \(s\) because it is about one commute; the interval for the mean does not.
- Trusting \(z = 1.96\) with five points. That interval covers the truth only about 88% of the time; the
  Student t value with 4 degrees of freedom is 2.776.
- Using the biased coin's own \(\sqrt{p(1-p)/n}\) when the question fixes the fair-coin standard error (9,996
  instead of 10,000).
- Saying "there is a 95% chance that \(\mu\) is in this interval". The interval is the random object.

### Follow-ups an interviewer asks next
- *Small \(n\)?* Use the t critical value with \(n - 1\) degrees of freedom; exact when the data are normal.
- *With 10,000 flips, how often do you actually catch the 51% coin?* About half the time, because its
  expected fraction sits exactly on the threshold. For power \(1 - \beta\) you need
  \((z_\alpha + z_\beta)^2/(4\epsilon^2)\), roughly 19,600 flips for 80% power at the two-sided 5% level.
- *Degrees of freedom for the unpooled t?* Welch-Satterthwaite:
  \((v_a + v_b)^2 / \big(v_a^2/(n_a - 1) + v_b^2/(n_b - 1)\big)\) with \(v = s^2/n\).
- *Interval for a proportion?* \(\hat p \pm z\sqrt{\hat p(1 - \hat p)/n}\), never wider than \(\pm z/(2\sqrt n)\).
