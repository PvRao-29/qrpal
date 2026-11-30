### The idea
A model with two parameters has two moments you can compute from data. Write the model's mean and variance as
functions of the parameters, set them equal to the sample's, and solve the two equations. No likelihood, no
optimisation: just algebra. The estimates are consistent (sample moments converge to the true ones) and are a
good starting point for a likelihood maximiser, even where they are not efficient.

### Derivation
**Gamma.** With shape \(k\) and scale \(\theta\), \(E[X] = k\theta\) and \(\mathrm{Var}(X) = k\theta^2\). Divide the
second by the first: \(\theta = \mathrm{Var}/E = v/m\). Then \(k = m/\theta = m^2/v\).

**Beta.** With \(s = a + b\), \(E[X] = a/s = m\) and \(\mathrm{Var}(X) = m(1-m)/(s+1)\). Solve the second for
\(s\): \(s = m(1-m)/v - 1\), then \(a = ms\), \(b = (1-m)s\). A beta needs \(s > 0\), so \(v < m(1-m)\). The bound
\(m(1-m)\) is the variance of a Bernoulli with mean \(m\), the most spread out a variable on \([0,1]\) with that
mean can be: data that are all 0s and 1s reach it and no beta fits them.

### Sanity checks
- \(k = m^2/v = 1/\mathrm{CV}^2\): the shape is the inverse squared coefficient of variation. An exponential
  (\(k = 1\)) has CV 1; a sample with CV 0.1 gives \(k \approx 100\), nearly normal.
- Rescale the data (say, from dollars to cents) and \(\theta\) scales with it while \(k\) does not move.
- \([1, 2, 3, 4]\): \(m = 2.5\), \(v = 1.25\), so \(k = 5\), \(\theta = 0.5\).

### Usual mistakes
- Computing \(v\) as \(\overline{x^2} - m^2\). With a mean of \(10^8\) and a spread of 1, both terms are about
  \(10^{16}\) and agree in every digit a double holds: the difference is noise or even negative. Subtract the
  mean first (two passes), or use Welford's update.
- Mixing up scale and rate. With rate \(\beta = 1/\theta\) the answers are \(\hat\beta = m/v\) and the same
  \(\hat k\).
- Using \(n - 1\): that is a different (also legitimate) estimator; the statement fixes \(n\) so that answers are
  comparable.
- Returning a beta fit when \(s \le 0\).

### Follow-ups an interviewer asks next
- *Is the moment estimator efficient?* Not for the gamma shape: the MLE solves \(\log k - \psi(k) = \log m - \overline{\log x}\)
  and has smaller variance, especially for small \(k\). Method of moments is the usual starting value for
  that Newton iteration.
- *How variable is \(\hat k\)?* By the delta method on \((m, v)\); it needs the fourth moment, and it is large
  when \(k\) is small.
- *Why not match higher moments?* Sample third and fourth moments are very noisy; use the lowest moments that
  identify the parameters.
- *Where does this show up in practice?* Fitting a gamma to trade sizes or waiting times, a beta to hit rates or
  recovery rates, and generalised method of moments in econometrics.
