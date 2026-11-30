### The idea
Integrating by parts against the Gaussian density trades one power of \(x\) for a derivative. That one step
gives every moment by recursion. For two jointly normal variables, \(X - Y\) is again normal, so \(E|X - Y|\)
is a one-dimensional integral, and the maximum follows from it by an identity.

### Derivation
For \(X \sim N(\mu, \sigma^2)\) the density satisfies \(f'(x) = -\frac{x - \mu}{\sigma^2} f(x)\), so for smooth
\(g\), \(E[(X - \mu)\,g(X)] = \sigma^2 E[g'(X)]\) (Stein's lemma). Take \(g(x) = x^{n-1}\):

$$E[X^n] = \mu\,E[X^{n-1}] + (n - 1)\,\sigma^2\,E[X^{n-2}], \qquad E[X^0] = 1,\ \ E[X^1] = \mu.$$

With \(\mu = 0\): odd moments vanish and \(E[X^{2k}] = (2k - 1)!!\,\sigma^{2k} = 1 \cdot 3 \cdots (2k - 1)\,\sigma^{2k}\),
so \(E[X^4] = 3\sigma^4\).

**Absolute difference.** \(D = X - Y \sim N(\delta, \tau^2)\) with \(\delta = m_1 - m_2\) and
\(\tau^2 = s_1^2 + s_2^2 - 2\rho s_1 s_2\). Split \(\int |u|\,f_D(u)\,du\) at zero; with \(a = \delta/\tau\),

$$E|D| = \tau\big[\,2\varphi(a) + a\,(2\Phi(a) - 1)\big] = \tau\sqrt{\tfrac{2}{\pi}}\;e^{-a^2/2} + \delta\,\operatorname{erf}\!\big(a/\sqrt2\big).$$

If \(\tau = 0\), \(D\) is the constant \(\delta\) and \(E|D| = |\delta|\).

**Maximum.** Since \(\max(x, y) = \tfrac12(x + y + |x - y|)\),

$$E[\max(X, Y)] = \tfrac12\big(m_1 + m_2 + E|X - Y|\big).$$

### Sanity checks
- \(\delta = 0\): \(E|D| = \tau\sqrt{2/\pi}\). Independent with sds 1 and 2: \(\sqrt5\,\sqrt{2/\pi} = \sqrt{10/\pi} \approx 1.784\).
- Two standard normals with correlation \(\rho\): \(E[\max] = \sqrt{(1 - \rho)/\pi}\). That is 0.564 at \(\rho = 0\),
  0 at \(\rho = 1\) (they are the same variable), and \(\sqrt{2/\pi}\) at \(\rho = -1\) (the max is \(|X|\)).
- \(|\delta| \gg \tau\): \(E|D| \to |\delta|\) and the maximum is just the larger mean.
- \(E[X^4]/\sigma^4 = 3\) is the kurtosis every "fat tails" comparison is made against.

### Usual mistakes
- Returning the central moment when \(\mu \ne 0\), or remembering \((n - 1)!!\) as \(n!!\).
- A plus sign on the covariance in \(\mathrm{Var}(X - Y)\).
- Integrating \(\max\) over the two regions \(x > y\) and \(x < y\) from scratch and running out of time.
- Dividing by \(\tau = 0\) when \(\rho = 1\) and \(s_1 = s_2\).

### Follow-ups an interviewer asks next
- *\(E[\min(X, Y)]\)?* \(m_1 + m_2 - E[\max]\).
- *\(E[e^X]\)?* \(e^{\mu + \sigma^2/2}\), by completing the square: the lognormal mean.
- *\(E[\max(X - K, 0)]\) for normal \(X\)?* \((\mu - K)\Phi(d) + \sigma\varphi(d)\) with \(d = (\mu - K)/\sigma\): the
  Bachelier call. \(E|X - K|\) is the straddle, which is where the \(\sqrt{2/\pi}\) comes from.
- *Variance of the max of two independent standard normals?* \(\max^2 + \min^2 = X^2 + Y^2\) and symmetry give
  \(E[\max^2] = 1\), so the variance is \(1 - 1/\pi\).
