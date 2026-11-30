### The idea
Keep three numbers: the count \(n\), the mean \(m\), and \(S = \sum (x_i - m)^2\), the sum of squared deviations
from the *current* mean. All three can be updated from the incoming value alone, and every subtraction is
between numbers as small as the data's spread, never as large as its level.

### Derivation
Add \(x\) to \(n - 1\) values that had mean \(m'\) and sum of squares \(S'\). The mean moves to

$$m = m' + \frac{x - m'}{n}.$$

The old points are now measured from a new centre, which adds \((n-1)(m - m')^2\), and the new point adds
\((x - m)^2\). Using \(m - m' = (x - m')/n\) and \(x - m = (n-1)(x - m')/n\), the two pieces combine to

$$S = S' + (x - m')(x - m).$$

That is Welford's update: one deviation from the old mean times one from the new. A removal is the same
identity read backwards. With \(d = x - m\),

$$m' = m - \frac{d}{n - 1}, \qquad S' = S - d\,(x - m').$$

The sample variance is \(S/(n - 1)\).

### Why the textbook formula fails
\(\big(\sum x^2 - (\sum x)^2/n\big)/(n - 1)\) subtracts two numbers of size \(n \times 10^{18}\) when the data sit
near \(10^9\). A double carries about 16 significant digits, so each is only known to within a few hundred,
while the answer is 30. On the four-value example it returns 0 or \(-170.7\), depending on the order of the
additions. Welford forms \(x - m\) first, which is accurate, and only then multiplies.

### Sanity checks
- 2, 4, 4, 4, 5, 5, 7, 9: mean 5, \(S = 32\), sample variance \(32/7\) (population variance 4).
- Adding a constant to every value must not change the variance: the test to run on any implementation.
- \(n\) or \(n - 1\)? Deviations are taken from the sample mean, which was fitted to the same data, so
  \(E[S] = (n - 1)\sigma^2\). Divide by \(n - 1\) to estimate \(\sigma^2\) without bias; divide by \(n\) only when
  the data are the whole population.

### Usual mistakes
- Updating \(S\) with \((x - m')^2\) or \((x - m)^2\) instead of the product of the two.
- In `remove`, dividing by \(n - 1 = 0\) when the last value leaves.
- Returning 0 instead of `None` for the variance of a single value.

### Follow-ups an interviewer asks next
- *Is removing as safe as adding?* No. It subtracts from \(S\), so removing an outlier leaves a small
  difference of large numbers. Long-lived rolling windows should be recomputed from scratch now and then.
- *No window to store at all?* Exponential weighting: with \(d = x - m\), set \(m \leftarrow m + \alpha d\) and
  \(v \leftarrow (1 - \alpha)(v + \alpha d^2)\).
- *Merge two summaries computed in parallel?* \(S = S_1 + S_2 + \frac{n_1 n_2}{n_1 + n_2}(m_1 - m_2)^2\).
