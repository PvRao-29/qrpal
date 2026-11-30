### The idea
The CLT keeps only the first two cumulants of \(S_n\). The third and fourth are not zero, they are just small:
\(\gamma/\sqrt n\) and \(\kappa/n\). Keep them in the characteristic function, expand the exponential in powers of
\(1/\sqrt n\), and every term is a polynomial in \(it\) times \(e^{-t^2/2}\), which inverts to a Hermite polynomial times
\(\varphi\). Cornish-Fisher is the same expansion read sideways: instead of correcting the probability at a fixed
point, correct the point at a fixed probability.

### Derivation
$$e^{\frac{\gamma(it)^3}{6\sqrt n} + \frac{\kappa(it)^4}{24n}} = 1 + \frac{\gamma(it)^3}{6\sqrt n} + \frac1n\Big(\frac{\kappa(it)^4}{24} + \frac{\gamma^2(it)^6}{72}\Big) + O(n^{-3/2}).$$

\((it)^r e^{-t^2/2}\) is the transform of \((-D)^r\varphi = \mathrm{He}_r\varphi\), and \(\int_{-\infty}^x \mathrm{He}_r\varphi = -\mathrm{He}_{r-1}(x)\varphi(x)\), so

$$P(S_n \le x) = \Phi(x) - \varphi(x)\Big[\frac{\gamma}{6\sqrt n}\mathrm{He}_2(x) + \frac1n\Big(\frac{\kappa}{24}\mathrm{He}_3(x) + \frac{\gamma^2}{72}\mathrm{He}_5(x)\Big)\Big] + O(n^{-3/2}),$$

with \(\mathrm{He}_2 = x^2 - 1\), \(\mathrm{He}_3 = x^3 - 3x\), \(\mathrm{He}_5 = x^5 - 10x^3 + 15x\).

**Inversion.** Write \(F = \Phi - \varphi(\varepsilon A + \varepsilon^2 B)\), \(\varepsilon = n^{-1/2}\), and \(q = z + \varepsilon a_1 + \varepsilon^2 a_2\). Using
\(\Phi(q) = \Phi(z) + \varphi(z)[\varepsilon a_1 + \varepsilon^2(a_2 - z a_1^2/2)]\) and \((\varphi A)' = \varphi(A' - zA)\), matching orders gives
\(a_1 = A\) and \(a_2 = B + AA' - zA^2/2\):

$$q_p = z + \frac{\gamma(z^2 - 1)}{6\sqrt n} + \frac1n\Big(\frac{\kappa(z^3 - 3z)}{24} - \frac{\gamma^2(2z^3 - 5z)}{36}\Big).$$

**Exact for gamma.** A sum of \(n\) Gamma(\(a\)) variables is Gamma(\(na\)), so
\(P(S_n \le x) = P\big(na,\ na + x\sqrt{na}\big)\), the regularised incomplete gamma function: series
\(\frac{y^a e^{-y}}{\Gamma(a+1)}\sum_k \frac{y^k}{(a+1)\cdots(a+k)}\) below the mean, a continued fraction for the upper
tail above it. For integer \(na\) it is a Poisson tail: \(P(\text{Poisson}(y) \ge na)\).

### Sanity checks
- Ten exponentials, \(x = 0\): exact 0.54207 (a Poisson(10) tail), one-term Edgeworth 0.54205, normal 0.5. The
  median of a right-skewed mean is below its mean.
- At \(x = \pm1\) the skewness correction vanishes (\(\mathrm{He}_2(\pm1) = 0\)).
- The 97.5% quantile for ten exponentials: 1.960 (normal), 2.259 (one term), 2.242 (two terms), 2.240 (exact).
- The error of the one-term expansion is \(O(1/n)\), of the two-term one \(O(n^{-3/2})\): quadrupling \(n\) divides them by
  about 4 and 8.

### Usual mistakes
- Using raw kurtosis (3 for the normal) where the expansion wants excess kurtosis.
- Sign errors: right skew (\(\gamma > 0\)) moves probability mass of \(S_n\) to the *left* of 0 at the centre and
  stretches the right tail, so upper quantiles move *up*.
- Dropping the \(\gamma^2\) term at order \(1/n\): it is as large as the kurtosis term for skewed data.
- Applying Edgeworth in the far tail. The truncated series is not a distribution function: it can be negative
  (as at \(x = -3\), \(n = 20\) for exponentials) or decreasing. Saddlepoint approximations behave much better there.

### Follow-ups an interviewer asks next
- *Why does the bootstrap beat the normal approximation?* For a studentised statistic its error is \(O(1/n)\):
  the bootstrap distribution reproduces the \(1/\sqrt n\) Edgeworth term automatically, because it uses the sample
  skewness.
- *Where does this show up in practice?* Cornish-Fisher VaR (adjusting a normal quantile for skew and
  kurtosis), the Sharpe ratio's standard error, and one-sided tests on skewed P&L.
- *What about a studentised mean?* The polynomials change: the \(1/\sqrt n\) term becomes
  \(\gamma(2x^2 + 1)\varphi(x)/(6\sqrt n)\), with the opposite sign of tilt.
- *Is the series convergent?* No, asymptotic only: for fixed \(n\), adding terms eventually makes it worse.
