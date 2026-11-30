### The idea
Everything the sample says about \(N\) is carried by its largest serial \(m\). The likelihood says \(N\) cannot
be below \(m\) and otherwise prefers \(N\) as small as possible; the sampling distribution of \(m\) says the
maximum undershoots \(N\) by about one average gap.

### Derivation
Every \(k\)-subset of \(\{1, \dots, N\}\) is equally likely, so the likelihood is \(1/\binom Nk\) for
\(N \ge m\) and zero otherwise. It decreases in \(N\), hence \(\hat N_{\text{MLE}} = m\).

The maximum equals \(j\) when the other \(k - 1\) serials come from the \(j - 1\) numbers below it:

$$P(m = j) = \frac{\binom{j-1}{k-1}}{\binom Nk}, \qquad
E[m] = \frac{k}{\binom Nk}\sum_{j=k}^{N}\binom jk = \frac{k\binom{N+1}{k+1}}{\binom Nk} = \frac{k\,(N+1)}{k+1},$$

using \(j\binom{j-1}{k-1} = k\binom jk\) and the hockey-stick identity. Solving \(E[m] = k(N+1)/(k+1)\) for \(N\):

$$\hat N = m\Big(1 + \frac1k\Big) - 1 = m + \frac{m - k}{k},$$

the maximum plus the average gap between the serials you saw.

**Continuous.** \(P(\max \le x) = (x/\theta)^n\), so the density is \(n x^{n-1}/\theta^n\),
\(E[\max] = n\theta/(n+1)\), and \(\frac{n+1}{n}\max\) is unbiased.

### Sanity checks
- One locomotive, number 60: \(2 \times 60 - 1 = 119\). A single uniform draw sits in the middle on average.
- If you saw every serial up to \(m\) (so \(k = m\)), the estimate is exactly \(m\).
- \(\mathrm{Var}(\hat N) = (N - k)(N + 1)/(k(k + 2)) \approx N^2/k^2\). The error falls like \(1/k\), not
  \(1/\sqrt k\): extremes pin down an endpoint much faster than averages do.
- MSE for the continuous case with \(\theta = 1\): the raw maximum has \(2/((n+1)(n+2))\), the unbiased
  version \(1/(n(n+2))\), which is smaller for \(n > 1\). The best multiple of the maximum is
  \(\frac{n+2}{n+1}\max\) with MSE \(1/(n+1)^2\): slightly biased, and better than both.

### Usual mistakes
- Answering \(2\bar x - 1\). It is unbiased, but its variance is \((k+2)/3\) times larger.
- Dropping the \(-1\), i.e. using the continuous formula on integer serials.
- Treating the draws as made with replacement.
- Thinking the MLE is unbiased. Since \(m \le N\) always, it can only err low.

### Follow-ups an interviewer asks next
- *Why is this the minimum-variance unbiased estimator?* \(m\) is a complete sufficient statistic, so an
  unbiased function of it is unique and optimal (Lehmann-Scheffé).
- *A Bayesian answer?* With a flat prior on \(N\) the posterior is proportional to \(1/\binom Nk\) for
  \(N \ge m\); its mean is \((m-1)(k-1)/(k-2)\) for \(k \ge 3\).
- *Serials start at an unknown number too?* Use the range: \((\max - \min)\frac{k+1}{k-1} - 1\) is unbiased
  for the count.
- *Which estimator would you actually use?* Depends on the loss: unbiased for averaging across many such
  problems, the shrunk multiple for squared error, a quantile of the posterior if under- and over-estimates
  cost different amounts.
