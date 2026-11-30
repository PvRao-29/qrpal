### The idea
The bootstrap is a precise mathematical object before it is a simulation: the distribution of \(T(x^*)\) when
\(x^*\) is \(n\) iid draws from the empirical distribution. Monte Carlo resampling only approximates it. For small
\(n\) you can compute it exactly, and the trick is to stop listing ordered resamples: a symmetric statistic only
sees how often each point was drawn, so you enumerate count vectors and weight each by how many ordered
resamples produce it.

### Derivation
**Counting.** A resample is a vector of counts \((c_1, \dots, c_n)\) with \(\sum c_j = n\). Stars and bars: \(n\) stars and
\(n - 1\) bars, so there are \(\binom{2n-1}{n}\) of them (10 for \(n = 3\), 92,378 for \(n = 10\)).

**Weights.** The counts are multinomial: \(P(c) = \dfrac{n!}{c_1!\cdots c_n!}\,n^{-n}\). The most likely resample is the
original sample itself (\(c = (1, \dots, 1)\), probability \(n!/n^n\)), but it is still rare: 0.0384 at \(n = 5\).

**Exact moments.** \(E^*[T] = \sum_c P(c)T(c)\) and \(\mathrm{Var}^*[T] = \sum_c P(c)(T(c) - E^*T)^2\). For the mean,
\(\mathrm{Var}^*(\bar x^*) = \hat\sigma^2/n\) with the plug-in (divide-by-\(n\)) variance: the bootstrap standard error of the
mean is \(\sqrt{(n-1)/n}\) times the usual \(s/\sqrt n\).

**The median in closed form (odd \(n = 2m + 1\)).** Rank the observations (ties by position). The resample median is
at most the \(k\)-th ranked point iff at least \(m + 1\) of the \(n\) draws land among the \(k\) lowest, and each draw does
so independently with probability \(k/n\):

$$P\big(\text{med}^* \le x_{(k)}\big) = P\big(\text{Bin}(n, k/n) \ge m + 1\big).$$

Difference over \(k\) to get the probabilities of each \(x_{(k)}\), then the moments: \(O(n^2)\) in all.

### Sanity checks
- \(n = 1\): one resample, bias and se are 0.
- \(\{1, 2, 3\}\): the median is 1, 2, 3 with probabilities 7/27, 13/27, 7/27, so its bootstrap variance is 14/27.
- The plug-in sd is biased down under resampling (\(E^*[\hat\sigma^{*2}] = \frac{n-1}{n}\hat\sigma^2\)), so its bootstrap bias is
  negative.

### Usual mistakes
- Enumerating multisets and weighting them equally. The \(\binom{2n-1}{n}\) multisets are **not** equally likely.
- Treating equal values as one point. The bootstrap draws observations, not distinct values; merging them
  changes the weights.
- Writing the median formula with \(k/n\) replaced by \((k - 1)/n\), or "at least \(m\)" instead of "at least \(m + 1\)":
  check it on \(\{1, 2, 3\}\).
- Computing \(E[T^2] - E[T]^2\) for data at a level of \(10^4\).

### Follow-ups an interviewer asks next
- *How many Monte Carlo resamples do you need?* For a standard error, a few hundred (its relative error is
  about \(1/\sqrt{2B}\)); for the tails of a percentile interval, a few thousand.
- *Why is the bootstrap standard error of the median rough at small \(n\)?* The bootstrap distribution sits on
  the \(n\) data points, so the median's bootstrap law is lumpy; smoothing (adding small noise) helps.
- *When is the bootstrap wrong even with infinitely many resamples?* For non-smooth functionals at the edge of
  the support, such as the maximum, and for heavy tails with infinite variance.
- *How do you bootstrap dependent data?* Resample blocks, not points.
