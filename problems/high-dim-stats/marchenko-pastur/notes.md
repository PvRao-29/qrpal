### The idea
A sample covariance matrix of pure noise does not have \(N\) eigenvalues equal to \(\sigma^2\). It has
\(N\) numbers spread over a band whose width depends only on \(y = N/T\): each eigenvalue is a maximum or a
minimum of a variance over some direction, and with \(N\) directions to choose from, chance gives some of them
far more (or less) variance than they really have. The Marchenko–Pastur law gives that band exactly, so it tells
you how large an eigenvalue has to be before it is evidence of a factor.

### Derivation
**Edges.** \(a = \sigma^2(1 - \sqrt y)^2\) and \(b = \sigma^2(1 + \sqrt y)^2\). They are the values where the
density vanishes; equivalently, the critical values of the inverse Stieltjes transform
\(z(m) = -1/m + y\sigma^2/(1 + \sigma^2 m)\).

**Tail mass.** Put \(m = \sigma^2(1 + y)\), \(h = 2\sigma^2\sqrt y\) (centre and half-width of the support) and
\(x = m + h\cos u\). Then \(\sqrt{(b - x)(x - a)} = h\sin u\) and \(dx = -h\sin u\,du\), so the singular
square roots disappear:

$$P(\lambda > t) = \frac{1}{2\pi\sigma^2 y}\int_0^{\psi} \frac{h^2 \sin^2 u}{m + h\cos u}\,du, \qquad \cos\psi = \frac{t - m}{h}.$$

This integrand is smooth, so Gauss–Legendre on \([0, \psi]\) converges fast (refine adaptively when \(y\) is
near 1, where \(m - h = a\) is tiny and the denominator nearly vanishes at \(u = \pi\)). For a closed form,
write \(h^2\sin^2 u = h^2 - (x - m)^2\) and divide by \(x\): the integrand is \(-ab/x + m - h\cos u\), and
\(\int_0^\psi du/(m + h\cos u) = \frac{2}{\sqrt{ab}}\arctan\big(\sqrt{a/b}\,\tan\tfrac{\psi}{2}\big)\). So

$$P(\lambda > t) = \frac{m\psi - h\sin\psi - 2\sqrt{ab}\,\arctan\big(\sqrt{a/b}\,\tan(\psi/2)\big)}{2\pi\sigma^2 y}.$$

At \(\psi = \pi\) this is \((m - \sqrt{ab})/(2\sigma^2 y)\), which is 1 for \(y \le 1\) and \(1/y\) for \(y > 1\),
because \(\sqrt{ab} = \sigma^2|1 - y|\).

**Quantile.** The tail is strictly decreasing on \([a, b]\), so bisection on \(t\) converges; 60 halvings
reach double precision.

### Sanity checks
- \(y = 1\), \(\sigma^2 = 1\): support \([0, 4]\), mass above 2 is \(1/2 - 1/\pi \approx 0.182\). More than half
  the eigenvalues lie below the true variance 1, because the density piles up near 0.
- Scaling: replacing \(\sigma^2\) by \(c\sigma^2\) multiplies every eigenvalue by \(c\), so the fraction above
  \(ct\) at \(c\sigma^2\) equals the fraction above \(t\) at \(\sigma^2\).
- Moments: the law has mean \(\sigma^2\) (the trace of \(S\) is unbiased) and second moment
  \(\sigma^4(1 + y)\), so the eigenvalues have variance \(\sigma^4 y\). Their spread is a pure
  dimension effect.
- 500 stocks and two years of daily data (\(y \approx 1\)): noise eigenvalues of a correlation matrix range
  from almost 0 to almost 4. The smallest ones are the most dangerous, because a minimum-variance optimiser
  loads on them.

### Usual mistakes
- Integrating \(f\) with Simpson's rule on \([a, b]\): the square-root endpoints cost you digits, and near
  \(y = 1\) the \(1/x\) factor near \(a \approx 0\) costs more.
- Forgetting the atom at zero for \(y > 1\), or counting it in the continuous mass. The continuous part has mass
  \(1/y\), not 1.
- Using \(\sigma\) instead of \(\sigma^2\) in the edges, or \(N/T\) the wrong way round.
- Reading the edges as a confidence band for each eigenvalue in a finite sample. The largest noise eigenvalue
  fluctuates around \(b\) on a scale of \(T^{-2/3}\) (Tracy–Widom), so in a small sample a few noise eigenvalues
  poke out past \(b\).

### Follow-ups an interviewer asks next
- *You see 3 eigenvalues of a 400-stock correlation matrix above \(b\). How many factors are there?* At least
  those, but the market eigenvalue is so large that it shrinks the others: rescale \(\sigma^2\) to
  \(1 - \lambda_1/N\) before comparing.
- *What if returns are fat-tailed or serially correlated?* The band widens; the law assumes i.i.d. entries
  with finite variance. Heavy tails push eigenvalues beyond \(b\).
- *Where is the largest noise eigenvalue for \(N = T\)?* About \(4\sigma^2\): four times the truth.
- *How does this explain why minimum-variance portfolios disappoint?* The smallest sample eigenvalues are
  far below the true ones, so the optimiser believes some directions are almost riskless.
