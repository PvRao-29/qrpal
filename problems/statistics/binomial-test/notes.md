### The idea
A p-value is the probability, computed as if the null were true, of data at least as extreme as what you saw.
For a count the null is a binomial pmf you can sum exactly. The only modelling choice is what "as extreme"
means on the far side of the distribution, and ranking outcomes by their probability answers that without
assuming symmetry.

### Derivation
Under \(H_0\), \(f(j) = \binom nj p_0^j (1 - p_0)^{n-j}\). Call an outcome at least as extreme as \(k\) when it is
no more likely than \(k\):

$$\text{p-value} = \sum_{j:\ f(j) \le f(k)} f(j).$$

When \(p_0 = \tfrac12\) the pmf is symmetric and unimodal, so for \(k > n/2\) this is \(2\,P(X \ge k)\), and it
is 1 when \(k = n/2\).

**Normal approximation.** \(X \approx N\big(np_0,\ np_0(1 - p_0)\big)\), so

$$z = \frac{k - np_0}{\sqrt{np_0(1 - p_0)}}, \qquad \text{p-value} \approx 2\big(1 - \Phi(|z|)\big) = \operatorname{erfc}\!\big(|z|/\sqrt2\big).$$

### Sanity checks
- 5 of 10 at \(p_0 = \tfrac12\): the observation is the mode, so every outcome counts and the answer is 1.
- 60 of 100: \(z = 2\) gives 0.0455, the exact test gives 0.0569. The z-test rejects at 5%, the exact test does
  not. A continuity correction (\(z = 9.5/5 = 1.9\)) gives 0.0574, close to exact.
- The one-sided tail \(P(X \ge 60)\) is 0.0284, not the 0.025 that "two sigma" suggests.
- 12 heads in 12 flips: \(2/2^{12}\).

### Usual mistakes
- Doubling the smaller tail when \(p_0 \ne \tfrac12\). That is a different convention: for 3 of 10 at
  \(p_0 = 0.2\) it gives 0.644 instead of 0.430.
- Comparing probabilities for equality without slack. The mirror-image outcome then drops out through
  rounding and the far tail disappears.
- Reporting \(P(X = k)\) alone, or a one-sided tail when the question is two-sided.
- Putting \(\hat p = k/n\) into the standard deviation of the z-score. The null fixes the variance at
  \(np_0(1 - p_0)\); using \(\hat p\) is a different (Wald) statistic.
- Reading the p-value as the probability that the null is true.

### Follow-ups an interviewer asks next
- *Why is the exact test conservative?* The attainable p-values are discrete, so the true rejection rate at a
  nominal 5% is below 5%.
- *When does the normal approximation break?* When \(np_0\) or \(n(1 - p_0)\) is small (below about 10): the pmf
  is skewed and the tails are wrong.
- *You check after every flip and stop once p < 0.05. Problem?* Yes. Optional stopping inflates the false
  positive rate; given enough flips a fair coin crosses the line with probability 1.
- *How do you get a confidence interval from this?* Invert the test: keep every \(p_0\) that is not rejected.
  With tail-based tests this is the Clopper-Pearson interval.
