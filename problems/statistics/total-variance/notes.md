### The idea
Split every deviation from the pooled mean into two legs: from the value to its own group mean, and from the
group mean to the pooled mean. When you square and add, the cross terms cancel inside each group, so the
total variance is exactly the sum of a within-group piece and a between-group piece.

### Derivation
For a value \(x\) in group \(g\), \(x - m = (x - m_g) + (m_g - m)\). Sum the squares over the group:

$$\sum_{x \in g}(x - m)^2 = \sum_{x \in g}(x - m_g)^2 + n_g(m_g - m)^2 + 2(m_g - m)\underbrace{\sum_{x \in g}(x - m_g)}_{=\,0}.$$

Add over groups and divide by \(N\):

$$\underbrace{\frac1N\sum_{\text{all}}(x - m)^2}_{\text{total}} = \underbrace{\sum_g \frac{n_g}{N}v_g}_{\text{within}} + \underbrace{\sum_g \frac{n_g}{N}(m_g - m)^2}_{\text{between}}.$$

The same statement for a random variable \(X\) and a label \(G\) is the **law of total variance**:

$$\mathrm{Var}(X) = E\big[\mathrm{Var}(X \mid G)\big] + \mathrm{Var}\big(E[X \mid G]\big),$$

which gives the mixture formula \(\sum_g w_g\sigma_g^2 + \sum_g w_g(\mu_g - \mu)^2\) with \(\mu = \sum_g w_g\mu_g\).

**As a regression.** Regress \(x\) on one dummy per group. The fitted value is the group mean, the residual
sum of squares is \(N \times\) within, the total sum of squares is \(N \times\) total, so
\(R^2 = 1 - \text{within}/\text{total} = \text{between}/\text{total}\).

### Sanity checks
- One group: between is 0. Every value its own group: within is 0 and the share explained is 1, which is
  overfitting in its purest form.
- Calm and stressed days with standard deviations 1 and 3, half each: variance 5, standard deviation 2.24,
  above the average standard deviation of 2. Average variances, never standard deviations.
- That same mixture has kurtosis 4.92 although each regime is normal (kurtosis 3). Switching volatility is
  the simplest source of fat tails.
- The identity needs divide-by-count variances and size weights. For the example, the \(n - 1\) variances
  are 2, 4 and 10 for the pooled data, and no weighting of 2 and 4 plus the same between term gives 10.

### Usual mistakes
- Averaging group variances or group means without the size weights.
- Mixing \(n\) and \(n - 1\) between the pieces.
- Leaving out the between term when combining regimes, or averaging the regime standard deviations.
- Reading a high share explained as evidence when there are many small groups.

### Follow-ups an interviewer asks next
- *Labels assigned at random: what share do \(k\) groups explain on average?* \((k - 1)/(N - 1)\), not zero.
- *Test whether the group means differ?* The \(F\) statistic
  \(\frac{\text{between}/(k-1)}{\text{within}/(N-k)}\); it is 9 for the example.
- *Unbiased estimate of the within-group variance?* \(N \cdot \text{within}/(N - k)\): one degree of freedom
  per fitted mean.
- *Variance of a sum of a random number \(M\) of independent terms?* Condition on \(M\):
  \(E[M]\,\mathrm{Var}(X) + \mathrm{Var}(M)\,E[X]^2\).
