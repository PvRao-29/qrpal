### The idea
Build the permutation by inserting the values \(1, 2, \dots, n\) one at a time into a growing row. When value \(i\) goes
in, it creates one inversion with each smaller value that ends up to its right, so it adds \(j\) inversions for
exactly one of its \(i\) possible gaps, \(j = 0, 1, \dots, i-1\). Every choice is equally likely and independent of the
others, so the inversion count is a sum of independent discrete uniforms.

### Derivation
**Counts.** The construction gives

$$\sum_k I_n(k)\,x^k = \prod_{i=1}^n (1 + x + \dots + x^{i-1}) = \prod_{i=1}^n\frac{1 - x^i}{1 - x},$$

and multiplying by \(1 + \dots + x^{i-1}\) is a sliding window sum: \(I_i(k) = P(k) - P(k - i)\) with \(P\) the prefix sums of
\(I_{i-1}\). That is \(O(nk)\) for all counts up to \(k\).

**Tail probability.** Sum the counts up to \(k\) exactly and divide by \(n!\) once.

**Moments.** \(J_i\) uniform on \(0..i-1\): \(E J_i = \frac{i-1}{2}\), \(\mathrm{Var}\,J_i = \frac{i^2-1}{12}\). Independence gives

$$E = \frac{n(n-1)}{4}, \qquad \mathrm{Var} = \sum_{i=1}^n \frac{i^2 - 1}{12} = \frac{n(n-1)(2n+5)}{72}.$$

With pair indicators instead: \(\binom n2\) pairs each inverted with probability \(1/2\); pairs sharing an element have
covariance \(\pm 1/12\), and the bookkeeping gives the same variance.

### Sanity checks
- \(I_n(1) = n - 1\) (adjacent swaps); \(I_n(k) = I_n(\binom n2 - k)\) by reversing the permutation.
- For \(n = 4\): 1, 3, 5, 6, 5, 3, 1.
- The distribution is close to normal for moderate \(n\): \(z = (k - \text{mean})/\text{sd}\). That is how Kendall's tau gets its
  large-sample test; the exact tail matters for small \(n\) and far tails.

### Usual mistakes
- A triple loop (value, count, window) instead of prefix sums: \(O(n^2k)\).
- Computing the probability as a ratio of floats of \(n!\) (overflows past \(n = 170\)).
- Assuming the pair indicators are independent: the variance would be \(\binom n2/4\), too small.

### Follow-ups an interviewer asks next
- *Distribution of Kendall's tau between two independent random rankings?* The discordant pairs are the inversions
  of a uniform permutation, so \(\tau = 1 - 4I/(n(n-1))\) has mean 0 and variance \(\frac{2(2n+5)}{9n(n-1)}\).
- *Inversions and bubble sort?* Each adjacent swap fixes exactly one inversion, so bubble sort does exactly \(I\) swaps.
- *Count inversions of a given array fast?* Merge sort, counting the cross pairs during the merge: \(O(n \log n)\).
