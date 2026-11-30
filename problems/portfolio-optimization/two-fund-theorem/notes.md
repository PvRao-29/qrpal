### The idea
Two linear constraints on a quadratic objective: the Lagrange condition says the optimal weights live in the
plane spanned by \(\Sigma^{-1}\mathbf 1\) and \(\Sigma^{-1}\mu\), and the constraints fix the two coefficients as
affine functions of the target. So the whole frontier is a straight line in weight space, which is the two-fund
theorem, and every quantity on it is a quadratic in the target with coefficients made of \(a, b, c, d\).

### Derivation
\(\Sigma w = \lambda_1\mathbf 1 + \lambda_2\mu\) gives \(w = \lambda_1\Sigma^{-1}\mathbf 1 + \lambda_2\Sigma^{-1}\mu\).
The constraints read \(a\lambda_1 + b\lambda_2 = 1\) and \(b\lambda_1 + c\lambda_2 = m\), so
\(\lambda_1 = (c - bm)/d\), \(\lambda_2 = (am - b)/d\), and

$$w(m) = g + hm, \qquad g = \frac{c\,\Sigma^{-1}\mathbf 1 - b\,\Sigma^{-1}\mu}{d}, \qquad h = \frac{a\,\Sigma^{-1}\mu - b\,\Sigma^{-1}\mathbf 1}{d}.$$

Since \(w(m_1)^\top\Sigma w(m_2) = \lambda_1(m_2) + \lambda_2(m_2)m_1\),

$$\operatorname{Cov}(m_1, m_2) = \frac{a m_1 m_2 - b(m_1 + m_2) + c}{d} = \frac1a + \frac{a}{d}\Big(m_1 - \frac ba\Big)\Big(m_2 - \frac ba\Big),$$

and the frontier variance is \(\sigma^2(m) = 1/a + (a/d)(m - b/a)^2\): a parabola in \((m, \sigma^2)\), a hyperbola
in \((\sigma, m)\) with vertex \((1/\sqrt a, b/a)\) (the global minimum-variance portfolio) and asymptotes
\(m = b/a \pm \sqrt{d/a}\,\sigma\). Setting the covariance to zero gives the zero-beta mean
\(m_z = b/a - (d/a^2)/(m - b/a)\), on the opposite side of the vertex.

**Numerics.** \(d/a = (\mu - \tfrac ba\mathbf 1)^\top\Sigma^{-1}(\mu - \tfrac ba\mathbf 1)\): compute it from the
centred means and the cancellation disappears.

### Sanity checks
- Two assets: the constraints alone determine \(w\), so the frontier is every portfolio of the two.
- \(d \ge 0\) by Cauchy–Schwarz, with equality iff \(\mu\) is constant.
- \(m_z\) of the tangency portfolio for rate \(r_f\) is \(r_f\): the zero-beta CAPM replaces the risk-free rate by
  the zero-beta return.
- \(\sqrt{d/a}\) is the slope of the asymptote: the largest Sharpe ratio available when the "risk-free rate" is
  the vertex mean \(b/a\).

### Usual mistakes
- Solving an \((n+2) \times (n+2)\) system for every target instead of noticing that the answer is linear in it.
- Taking \(ac - b^2\) literally when the means are close: here the test with means that agree to five digits
  loses about nine digits of \(d\).
- Confusing the frontier in \((\sigma^2, m)\) (a parabola) with the one in \((\sigma, m)\) (a hyperbola), or
  calling the lower branch efficient.
- Thinking the zero-beta portfolio has zero variance: it has zero covariance with one particular frontier
  portfolio, and plenty of variance of its own.

### Follow-ups an interviewer asks next
- *Where does the risk-free asset change this?* The frontier becomes the straight line from \(r_f\) tangent to
  the hyperbola, and the tangency point replaces the second fund.
- *What do inequality constraints do to the two-fund theorem?* It breaks: with no shorting the frontier is
  piecewise, a different two-fund pair on each stretch where the set of held assets is fixed (corner portfolios).
- *How do you get the frontier for an added asset cheaply?* Update \(a, b, c\) with the bordered-inverse
  (Schur complement) formula in \(O(n^2)\).
- *Is the frontier covariance formula useful?* It gives every frontier portfolio's beta to any other, which is
  the content of the (zero-beta) CAPM: \(\mu_i - m_z = \beta_i(m - m_z)\) for the frontier portfolio of mean \(m\).
