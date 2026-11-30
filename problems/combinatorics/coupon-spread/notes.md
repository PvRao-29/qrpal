### The idea
\(T\) is a sum of independent geometric waits, one per new coupon, so its variance is the sum of their variances. For
the deadline, "all types seen by draw \(m\)" is an intersection of \(n\) events that inclusion-exclusion handles exactly,
but the resulting alternating sum is useless in floating point. The number of distinct types seen is a Markov chain
that only moves up, and stepping its distribution forward adds non-negative numbers only.

### Derivation
**Variance.** With \(k\) types still missing, a draw is new with probability \(k/n\), and the wait \(G\) is geometric:
\(\mathrm{Var}\,G = (1-p)/p^2\). Independence (each wait starts afresh) gives

$$\mathrm{Var}\,T = \sum_{k=1}^n \frac{1 - k/n}{(k/n)^2} = n^2\sum_{k=1}^n\frac1{k^2} - n\sum_{k=1}^n \frac1k \approx \frac{\pi^2}{6}n^2.$$

So the standard deviation is about \(1.28n\), the same order as the mean's excess over \(n\ln n\).

**Deadline.** Inclusion-exclusion over the set of types never seen:

$$P(T \le m) = \sum_{j=0}^{n}(-1)^j\binom nj\Big(1 - \frac jn\Big)^m = \frac{n!\,S(m, n)}{n^m}.$$

In floats the terms reach \(\binom{n}{n/2} \approx 10^{59}\) for \(n = 200\) while the answer can be \(10^{-85}\). Either compute the
integer \(\sum_j (-1)^j\binom nj (n-j)^m\) exactly and divide once, or run the chain: \(d_{t+1}(j) = d_t(j)\frac jn + d_t(j-1)\frac{n-j+1}{n}\).

**Exactly at \(m\).** \(P(T = m) = P(\text{exactly } n - 1 \text{ seen after } m - 1) \cdot \frac1n\). Taking \(P(T \le m) - P(T \le m - 1)\)
subtracts two close numbers again.

**Unequal probabilities.** \(P(T > t) = \sum_{\emptyset \ne S}(-1)^{|S|+1}(1 - p_S)^t\). Since \(E T = \sum_{t \ge 0}P(T > t)\) and
\(E T^2 = \sum_{t\ge0}(2t+1)P(T > t)\), summing geometric series gives \(E T = \sum_S \pm 1/p_S\) and \(E T^2 = \sum_S \pm (2 - p_S)/p_S^2\).

### Sanity checks
- \(n = 2\): \(T = 1 + \text{Geometric}(1/2)\), variance 2. A die: 38.99, so \(14.7 \pm 6.2\) rolls.
- \(P(T \le n) = n!/n^n\); \(P(T \le m) \to 1\) like \(1 - n(1 - 1/n)^m\) for large \(m\).
- The median of \(T\) is near \(n\ln n - n\ln\ln 2 \approx n \ln n + 0.37n\), below the mean \(n\ln n + 0.58n\): the distribution is right-skewed (Gumbel).

### Usual mistakes
- Adding the variances of dependent pieces, or forgetting that each geometric wait counts the successful draw.
- The alternating sum in floats, or \(P(T = m)\) as a difference of two CDF values.
- Using the normal approximation: \((T - n\ln n)/n\) tends to a Gumbel law, not a normal.

### Follow-ups an interviewer asks next
- *How many draws until you are 95% sure of a full set of six?* Smallest \(m\) with \(P(T \le m) \ge 0.95\): 27.
- *Expected number of types seen exactly once after \(m\) draws?* \(m(1 - 1/n)^{m-1}\), by indicators.
- *Expected number of types still missing after \(m\) draws?* \(n(1 - 1/n)^m \approx ne^{-m/n}\); it reaches 1 near \(m = n\ln n\), which
  is why the mean of \(T\) sits there.
