### The idea
If the labels mean nothing, the split you observed is one draw, uniformly at random, from all the ways of
calling \(n_a\) of the pooled numbers "a". The p-value is then a pure counting question: how many of those
splits look at least as extreme as yours? Listing them is hopeless, but the statistic depends on a split
only through **one integer**, the sum of the values labelled "a". So you need the number of subsets of each
size and sum, which is a small dynamic program.

### Derivation
**Reduce to a sum.** Let \(N = n_a + n_b\), \(T\) the pooled total and \(S\) the sum of the values labelled
"a". Then

$$\operatorname{mean}(a^*) - \operatorname{mean}(b^*) = \frac{S}{n_a} - \frac{T - S}{n_b} = \frac{N S - n_a T}{n_a n_b}.$$

This increases with \(S\), so "difference at least the observed one" is just \(S \ge S_{\text{obs}}\), and
"absolute difference at least the observed one" is \(|NS - n_aT| \ge |NS_{\text{obs}} - n_aT|\): integers on
both sides, so ties are decided exactly.

**Count subsets by size and sum.** Let \(W_j(s)\) be the number of ways to choose \(j\) of the values
processed so far with sum \(s\). Start from \(W_0(0) = 1\). Each new value \(v\) is either left out or put
in:

$$W_j(s) \leftarrow W_j(s) + W_{j-1}(s - v), \qquad j = n_a, n_a - 1, \dots, 1.$$

Going downwards in \(j\) uses each value at most once. Subtract the smallest value from all of them first so
sums start at zero; that shifts \(S\) and \(S_{\text{obs}}\) together and leaves \(NS - n_aT\) unchanged.
Finally

$$p_{\text{one}} = \frac{\sum_{s \ge S_{\text{obs}}} W_{n_a}(s)}{\binom{N}{n_a}}, \qquad p_{\text{two}} = \frac{\sum_{s:\,|Ns - n_aT| \ge |NS_{\text{obs}} - n_aT|} W_{n_a}(s)}{\binom{N}{n_a}}.$$

With values spanning a range \(R\), sums of \(n_a\) values span at most \(n_a R\), so the cost is
\(O(N \cdot n_a \cdot n_a R)\): about two million additions at 30 a side, against \(10^{17}\) relabelings.

### Sanity checks
- \(\sum_s W_{n_a}(s) = \binom{N}{n_a}\). The permutation mean of \(S\) is \(n_aT/N\) and its variance is
  \(\frac{n_a n_b}{N - 1}\sigma^2\), with \(\sigma^2\) the divide-by-\(N\) variance of the pooled values.
- The p-value can never be below \(1/\binom{N}{n_a}\): three against three cannot beat 0.05, and four
  against four cannot beat \(1/70\). Tiny samples cannot be very significant, whatever they show.
- Equal group sizes: swapping the labels sends \(S\) to \(T - S\), so the distribution is symmetric and the
  two-sided value is twice the one-sided one (when the observed difference is positive). With unequal sizes
  and skewed data it is not: \([6, 11]\) against \([0, 2, 8]\) gives 0.2 and 0.3.
- Adding a constant to every value, or multiplying by a positive one, changes nothing.

### Why it needs no distribution, and what it does need
Nothing above mentions normality, variances or sample size. The only assumption is that, under the null,
the joint distribution of the \(N\) observations does not change when you permute them. That is
**exchangeability**; independent draws from one distribution satisfy it, and so does any design in which the
labels were assigned at random.

Daily returns are usually **not** exchangeable in time: volatility clusters and returns are autocorrelated.
Shuffling them destroys that structure, the shuffled world looks tamer than the real one, and the p-value
comes out too small. Shuffle only what is exchangeable: whole blocks of days, the randomised on/off
assignment itself, or one series against another by circular shifts.

### Usual mistakes
- Sampling relabelings when an exact answer is asked for, or reporting \(p = 0\) from a sample. The observed
  split always counts, so the Monte Carlo estimate is \((1 + \text{hits})/(1 + B)\).
- Comparing floating-point means, which breaks exact ties (they are everywhere when \(n_a = n_b\)).
- Computing a small tail as one minus the big one in floating point.
- Doubling the one-sided value when the groups differ in size.
- Counting distinct sets of values instead of labelings when values repeat.

### Follow-ups an interviewer asks next
- *A different statistic, say the median or a Sharpe ratio?* The test is still valid, but the counting trick
  is gone; sample relabelings.
- *Paired data (same days, two strategies)?* Flip the sign of each difference: \(2^n\) equally likely sign
  patterns, counted by the same kind of sum DP.
- *How does this relate to the rank-sum test?* Replace the values by their ranks and run this test: that is
  Wilcoxon-Mann-Whitney.
- *Large samples?* \(S\) is close to normal with the mean and variance above, which recovers the two-sample
  z-test.
- *Faster?* Pack each \(W_j\) into one big integer with 64 bits per sum; the update is a shift and an add.
