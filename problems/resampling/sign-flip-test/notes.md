### The idea
Symmetry about zero is a group invariance: flipping the sign of any day's difference leaves the joint law
unchanged under the null. So conditional on the magnitudes, the observed sign pattern is a uniform draw from
\(2^n\) patterns, and the p-value is a count. Counting by brute force is \(2^n\); the useful reduction is that the
statistic only depends on **which subset is negative**, through that subset's sum.

### Derivation
Let \(a_i = |d_i|\) in integer cents, \(A = \sum a_i\), and \(N = \sum_{d_i < 0} a_i\). A pattern whose negative set is \(F\) has
sum \(A - 2X_F\), with \(X_F = \sum_{i \in F} a_i\). The observed sum is \(A - 2N\), so

$$p_{\text{one-sided}} = \frac{\#\{F : X_F \le N\}}{2^n}, \qquad p_{\text{two-sided}} = \frac{\#\{F : X_F \le \min(N, A - N)\} + \#\{F : X_F \ge \max(N, A - N)\}}{2^n}.$$

Count subsets by sum with the knapsack recursion \(c'[s] = c[s] + c[s - a]\), one value at a time: \(O(nA)\) with
\(A \le 30 \times 5000\). Meet-in-the-middle (sort the \(2^{15}\) subset sums of each half and count pairs) also works.

Signed rank: the same count over doubled midranks (integers), with \(W^+\) the sum of ranks of the positive days.

### Sanity checks
- All \(n\) differences positive: only the observed pattern reaches the observed sum, \(p = 2^{-n}\).
- A zero difference contributes nothing whichever sign it gets: it doubles every count and the p-value is
  unchanged.
- Negate every difference and the one-sided p-values satisfy \(p(d) + p(-d) = 1 + P(\text{exact tie})\).
- With equal group sizes of \(\pm\) and equal magnitudes the sum is 0 and the two-sided p-value is 1.

### Usual mistakes
- Comparing floats: \(0.1 + 0.2 \ne 0.3\), and ties must count. Convert to integer cents first.
- Using the mean of the absolute differences, or permuting the differences across days: neither changes
  under the null in the right way. The randomisation is over signs.
- Computing \(1 - P(\text{smaller})\) in floating point for a p-value of \(10^{-9}\).
- Ranking zeros in the signed-rank test (the usual convention drops them), or breaking ties arbitrarily
  instead of with midranks.

### Follow-ups an interviewer asks next
- *What does the test assume?* Independence across days and symmetry of each difference about 0. A
  skewed but zero-mean difference can be rejected, so this tests symmetry, not just the mean.
- *Why pair at all?* Pairing removes day effects (volatility, volume) common to both algorithms; the
  two-sample permutation test would leave them in the noise.
- *When \(n\) is large?* \(\sum s_i|d_i|\) is approximately normal with variance \(\sum d_i^2\), giving
  \(z = \sum d_i/\sqrt{\sum d_i^2}\), which is close to a \(t\)-test.
- *Efficiency of the signed-rank test?* About 95% of the \(t\)-test's for normal data, and much better for heavy
  tails; never below 86.4% for symmetric distributions.
