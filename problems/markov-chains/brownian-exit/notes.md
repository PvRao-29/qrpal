### The idea
Brownian motion with drift is the small-step limit of a biased walk, and every ruin formula has a continuous
twin in which \(r^k\) becomes \(e^{-\theta x}\) with \(\theta = 2\mu/\sigma^2\). Two martingales and optional
stopping give the exit side and the exit time; reflection gives the maximum.

### Derivation
**Exit side.** By Ito, \(e^{-\theta X_t}\) has drift \(\left(-\theta\mu + \tfrac12\theta^2\sigma^2\right)e^{-\theta X_t}\),
which vanishes for \(\theta = 2\mu/\sigma^2\). Stop it at \(T\), with \(P = P(X_T = a)\):

$$1 = P e^{-\theta a} + (1 - P)\,e^{\theta b} \quad\Longrightarrow\quad
P = \frac{e^{\theta b} - 1}{e^{\theta b} - e^{-\theta a}} = \frac{1 - e^{-\theta b}}{1 - e^{-\theta (a + b)}} .$$

**Exit time.** \(X_t - \mu t\) is a martingale, so \(E[X_T] = \mu\,E[T]\):

$$E[T] = \frac{a P - b\,(1 - P)}{\mu} .$$

**No drift.** Use \(X_t\) and \(X_t^2 - \sigma^2 t\) instead: \(P = b/(a + b)\) and \(E[T] = ab/\sigma^2\).

**Maximum.** Reflect the path after it first reaches \(a\). Paths that reach \(a\) and finish below it are in
one-to-one correspondence with paths that finish above it, so

$$P\Big(\max_{s \le t} \sigma W_s \ge a\Big) = 2\,P(\sigma W_t \ge a) = \operatorname{erfc}\!\Big(\frac{a}{\sigma\sqrt{2t}}\Big).$$

### Sanity checks
- \(\mu > 0\) must give \(P > b/(a + b)\). With \(a = b\): \(P = 1/(1 + e^{-\theta a})\), a logistic curve, and
  \(E[T] = (a/\mu)\tanh(\theta a/2)\).
- Strong drift: \(P \to 1\) and \(E[T] \to a/\mu\), distance over speed.
- Units: \(\theta\) is 1/length and \(ab/\sigma^2\) is a time.
- Touching one standard deviation at some point has probability 0.317, twice the chance of finishing above it.

### Usual mistakes
- The sign of the exponent, or \(\sigma\) where \(\sigma^2\) belongs in \(\theta\).
- Evaluating the drift formulas at tiny \(\mu\): `exp(x) - 1` is rounding noise, and the exit time divides it by
  \(\mu\). Use `expm1`, and the driftless value (or a series in \(\theta\)) for the time.
- Forgetting the factor 2 in the maximum, or applying plain reflection when there is drift.

### Follow-ups an interviewer asks next
- One barrier only, \(\mu > 0\): chance of ever touching \(-b\)? (\(e^{-2\mu b/\sigma^2}\); and \(E[T_a] = a/\mu\).)
- Density of the driftless first-passage time to \(a\)? (\(\frac{a}{\sigma\sqrt{2\pi t^3}}\,e^{-a^2/(2\sigma^2 t)}\); its mean is infinite.)
- The maximum with drift? (\(\bar\Phi\big(\tfrac{a - \mu t}{\sigma\sqrt t}\big) + e^{2\mu a/\sigma^2}\,\bar\Phi\big(\tfrac{a + \mu t}{\sigma\sqrt t}\big)\), with \(\bar\Phi = 1 - \Phi\).)
