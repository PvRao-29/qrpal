### The idea
Multiplying a base distribution by \(e^{\eta x}\) and renormalising (an **exponential tilt**) is the whole of a
one-parameter exponential family: Bernoulli, binomial and Poisson are all tilts of a fixed base. Everything
follows from the normaliser \(A(\eta) = \log\sum_x h(x)e^{\eta x}\): it generates the cumulants, it is convex, and
the likelihood of a sample depends on the data only through \(\sum x_i\).

### Derivation
**Cumulants.** \(A'(\eta) = \sum_x x\,h(x)e^{\eta x}/\sum_x h(x)e^{\eta x} = E_\eta[X]\), and differentiating again,
\(A''(\eta) = E_\eta[X^2] - E_\eta[X]^2 = \mathrm{Var}_\eta(X) > 0\).

**Sufficiency.** \(\log P(x_1..x_n \mid \eta) = \sum_i \log h(x_i) + \eta\sum_i x_i - nA(\eta)\). The first term does
not involve \(\eta\), so by the factorisation theorem \(T = \sum x_i\) is sufficient, and

$$\log\frac{P(x \mid \eta_1)}{P(x \mid \eta_0)} = (\eta_1 - \eta_0)\sum_i x_i - n\big(A(\eta_1) - A(\eta_0)\big).$$

**MLE.** The score is \(\sum x_i - nA'(\eta)\), so \(\hat\eta\) solves \(E_{\hat\eta}[X] = \bar x\): moment matching
*is* maximum likelihood in an exponential family. \(A'\) rises strictly from \(\min x\) to \(\max x\), so a finite
root exists exactly when \(\bar x\) is strictly inside; Newton's step is \((\bar x - A')/A''\).

**Numerics.** \(A\) is a log-sum-exp (subtract the largest exponent first). Compute the variance as
\(\sum p(x)(x - \text{mean})^2\): at \(\eta = 30\) on \(\{0,1,2\}\) it is about \(e^{-30} \approx 10^{-13}\), while
\(E[X^2] - E[X]^2\) is \(4 - 4\) with an error of \(10^{-15}\). For the ratio, \(A(\eta_1) - A(\eta_0) = \log E_{\eta_0}[e^{(\eta_1 - \eta_0)X}]\)
avoids subtracting two large numbers.

### Sanity checks
- Base \(1/k!\): \(A(\eta) = e^\eta\), and mean = variance = \(e^\eta\): Poisson\((e^\eta)\).
- Base \(\binom nk\): \(A(\eta) = n\log(1 + e^\eta)\), mean \(np\), variance \(np(1-p)\) with \(p = e^\eta/(1+e^\eta)\).
  \(\eta\) is the log-odds.
- All heads: \(\bar x = \max\), the likelihood keeps rising as \(\eta \to \infty\); the MLE is \(p = 1\), on the
  boundary, \(\eta = \infty\).

### Usual mistakes
- Exponentiating \(\eta x\) directly (overflow at \(\eta = 800\)).
- Computing a variance as \(E[X^2] - E[X]^2\).
- Using the individual observations when only their sum matters, then getting a different answer for two
  samples with the same sum (impossible for the true MLE).
- Returning a huge finite \(\eta\) when \(\bar x\) sits on the edge of the support.

### Follow-ups an interviewer asks next
- *What is the Fisher information for \(\eta\)?* \(A''(\eta)\), the variance of \(X\); for the mean parameter
  \(\mu = A'(\eta)\) it is \(1/\mathrm{Var}(X)\), so \(\bar x\) attains the Cramér-Rao bound.
- *Why is the log-likelihood concave?* It is linear in \(\eta\) minus \(nA(\eta)\), and \(A\) is convex.
- *Where does tilting show up in finance?* Esscher transforms and risk-neutral changes of measure; importance
  sampling for rare events; large deviations (Cramér's theorem uses exactly this \(A\)).
- *What is a minimal sufficient statistic?* One that is a function of every other sufficient statistic; here
  \(\sum x_i\) itself.
