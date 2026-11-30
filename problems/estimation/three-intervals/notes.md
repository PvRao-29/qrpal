### The idea
An interval is the set of parameter values a test does not reject. Three standard asymptotic tests give three
intervals. **Wald** evaluates the standard error at the estimate and goes \(\pm z\) of it. **Score** (Wilson)
evaluates the standard error at each candidate \(p\), which is the honest null standard error, and keeps the
\(p\) that pass. **Likelihood ratio** keeps every \(p\) whose log-likelihood is within \(z^2/2\) of the best. They
agree for large \(n\) and \(p\) away from 0 and 1, and disagree exactly where it matters: few successes.

### Derivation
**Wald:** \(\hat p \pm z\sqrt{\hat p(1-\hat p)/n}\).

**Score:** square \(|\hat p - p| \le z\sqrt{p(1-p)/n}\) to get \((1 + \tfrac{z^2}n)p^2 - (2\hat p + \tfrac{z^2}n)p + \hat p^2 \le 0\), so

$$p = \frac{\hat p + \frac{z^2}{2n} \pm z\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}}.$$

The product of the roots is \(\hat p^2/(1 + z^2/n)\): use it for the lower root when that root is small, because
"centre minus half" subtracts two nearly equal numbers. At \(k = 0\) the interval is \([0, z^2/(n + z^2)]\).

**Likelihood ratio:** \(D(p) = 2[k\log(\hat p/p) + (n - k)\log\frac{1-\hat p}{1-p}] \le z^2\). \(D\) is convex with its minimum
at \(\hat p\), so each end is one root, found by bisection or Newton. At \(k = 0\), \(D(p) = -2n\log(1-p)\) and the upper end
is \(1 - e^{-z^2/(2n)} \approx z^2/(2n)\) (for \(z = 1.96\), about \(1.92/n\)).

### Sanity checks
- Five in ten, \(z = 2\): Wald \([0.184, 0.816]\), score \([0.233, 0.767]\), LR \([0.213, 0.787]\). Score is pulled towards
  \(\tfrac12\) (its centre is \(\hat p\) shrunk towards \(\tfrac12\)).
- Zero in \(n\): Wald says \([0, 0]\), an absurd claim of certainty. The score's upper end is about \(z^2/n\); the
  LR's about \(z^2/(2n)\); the exact one-sided "rule of three" says \(3/n\) at 95%.
- All three are within \(O(1/n)\) of each other when \(n\hat p(1-\hat p)\) is large.

### Usual mistakes
- Clipping Wald to \([0, 1]\) and believing that fixes it: the coverage problem is the variance estimate, not the
  range.
- Computing the score interval's lower end as centre minus half when it is \(10^{-14}\): only a few digits survive.
- Writing \(1 - \exp(\cdot)\) and \(n\log(1 - p)\) without `expm1` / `log1p` at \(n = 10^{12}\).
- Finding the LR roots in \(\log(1 - p)\) and then recovering a tiny \(p\) as \(1 - e^{v}\): the digits are gone.

### Follow-ups an interviewer asks next
- *Which would you use?* Wilson (or Agresti-Coull, a Wald interval around the Wilson centre); exact
  Clopper-Pearson when guaranteed coverage matters more than length.
- *Why does Wald undercover?* At the true \(p\), samples whose \(\hat p\) falls near the edge get a too-small
  standard error; the coverage oscillates with \(n\) and collapses near 0 and 1 (see the Hard problem).
- *Is the LR interval invariant?* Yes, under any monotone reparameterisation (log-odds, say); Wald is not.
- *Where does this show up?* Hit rates, fill rates and default rates with few events, which is most of the time.
