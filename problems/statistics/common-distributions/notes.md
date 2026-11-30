### The idea
Each formula is a short counting argument, and the four are two pairs. The Poisson is the binomial with many
trials and a small success probability; the exponential is the geometric with many tiny time steps. Derive
them once and the conventions (which \(k\), rate or mean) stop being a memory test.

### Derivation
**Binomial.** One particular sequence with \(k\) successes has probability \(p^k(1-p)^{n-k}\), and there are
\(\binom nk\) of them:

$$P(K = k) = \binom nk p^k (1 - p)^{n-k}.$$

**Geometric.** \(k - 1\) failures, then a success: \(P(K = k) = (1 - p)^{k-1}p\).

**Poisson.** Put \(p = \lambda/n\) in the binomial and let \(n \to \infty\) with \(k\) fixed:
\(\binom nk (\lambda/n)^k \to \lambda^k/k!\) and \((1 - \lambda/n)^{n-k} \to e^{-\lambda}\), so

$$P(K = k) = e^{-\lambda}\frac{\lambda^k}{k!}.$$

**Exponential.** Cut \([0, t]\) into slices of length \(dt\), each holding an event with probability
\(\lambda\,dt\). No event in any slice: \((1 - \lambda\,dt)^{t/dt} \to e^{-\lambda t} = P(X > t)\).

**Memoryless.** \(P(X > s + t \mid X > s) = e^{-\lambda(s+t)}/e^{-\lambda s} = e^{-\lambda t}\). The age \(s\) cancels.

### Sanity checks
- Means and variances: binomial \(np,\ np(1-p)\); Poisson \(\lambda,\ \lambda\); geometric \(1/p,\ (1-p)/p^2\);
  exponential \(1/\lambda,\ 1/\lambda^2\).
- A one-in-\(n\) event tried \(n\) times fails to happen with probability about \(e^{-1} \approx 37\%\). No six
  in six rolls: \((5/6)^6 = 0.335\).
- The Poisson error is governed by \(p\), not \(n\): the total gap \(\sum_k |\text{binomial} - \text{Poisson}|\)
  is at most \(2np^2 = 2\lambda p\) (Le Cam), and in practice stays near \(p/2\) however large \(n\) is. With
  \(n = 100,\ p = 0.02\) the two agree to about 1%; with \(p = 0.5\) the Poisson is useless, because its
  variance \(np\) is double the binomial's \(np(1-p)\).
- The geometric is memoryless too: \(P(K > m + j \mid K > m) = (1-p)^j\). These are the only two memoryless
  laws.

### Usual mistakes
- Geometric off by one: \((1-p)^k p\) counts failures *before* the first success, a different convention.
- Returning the CDF \(1 - e^{-\lambda t}\) or the density \(\lambda e^{-\lambda t}\) for the survival, or using
  \(e^{-t/\lambda}\) (confusing the rate with the mean).
- Dropping \(\binom nk\), or the \(e^{-\lambda}\).
- "It has not happened for a while, so it is due." Not for a memoryless wait.

### Follow-ups an interviewer asks next
- *Sum of independent Poissons?* Poisson, with the means added.
- *Minimum of independent exponentials with rates \(\lambda_i\)?* Exponential with rate \(\sum\lambda_i\); the
  \(i\)-th is the first with probability \(\lambda_i/\sum_j\lambda_j\).
- *Gaps between events are exponential with rate \(\lambda\). Number of events by time \(t\)?* Poisson with
  mean \(\lambda t\).
- *When is a normal approximation to the binomial reasonable?* When \(np\) and \(n(1-p)\) are both at least
  about 10; use the Poisson instead when \(p\) is small.
