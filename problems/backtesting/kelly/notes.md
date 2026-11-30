### The idea
Wealth compounds, so after many rounds it is a product of per-round multipliers, and the log of a product is a sum.
By the law of large numbers the growth rate per round is \(E[\log(1 + f r)]\). Kelly sizing maximises that: one
concave function of \(f\), one derivative.

### Derivation
**Two outcomes** (\(+a\) with probability \(p\), \(-\ell\) with probability \(q = 1-p\)):

$$g(f) = p\log(1 + fa) + q\log(1 - f\ell), \qquad g'(f) = \frac{pa}{1 + fa} - \frac{q\ell}{1 - f\ell} = 0 \ \Longrightarrow\ f^* = \frac{pa - q\ell}{a\ell} = \frac{p}{\ell} - \frac{q}{a}.$$

The binary bet is \(a = b\), \(\ell = 1\): \(f^* = p - q/b\), "edge over odds". At even odds it is \(2p - 1\). A
negative value means the bet is unfavourable, so you stake nothing.

**Continuous.** By Ito, \(d\log W = (f\mu - \tfrac12 f^2\sigma^2)\,dt + f\sigma\,dB\). The drift is a parabola in \(f\)
with maximum at \(f^* = \mu/\sigma^2\) and peak growth \(\mu^2 / (2\sigma^2)\), half the squared Sharpe ratio.

**Empirical.** \(g(f) = \frac1n\sum \log(1 + f r_i)\) is strictly concave, \(g'(0) = \bar r\), and
\(g'(f) \to -\infty\) as \(f \to 1/|\min r|\). So if \(\bar r > 0\) and some \(r_i < 0\), the equation
\(\frac1n\sum r_i/(1 + f r_i) = 0\) has exactly one root in between: bisect on it.

### Sanity checks
- Die game (+1 on five faces, -4 on a six): \(f^* = \tfrac{5/6}{4} - \tfrac{1/6}{1} = \tfrac1{24} \approx 4.2\%\), although
  the bet wins five times in six. The Gaussian shortcut \(\mu/\sigma^2\) gives 4.8%: it ignores the left tail.
- The parabola \(f\mu - \tfrac12 f^2\sigma^2\) is zero at \(2f^*\) and negative beyond. Half Kelly keeps 3/4 of the
  growth with half the volatility. Over-betting costs more than under-betting.
- At full Kelly the portfolio's volatility equals the Sharpe ratio: a Sharpe 1 strategy would run at 100% a year.

### Usual mistakes
- Quoting \(2p - 1\) when the odds are not even, or dividing the edge by the wrong side of the bet.
- Returning a negative stake for a bad bet in a game where you cannot take the other side.
- Applying \(\mu/\sigma^2\) to skewed returns, or forgetting that \(f\) must stay below \(1/|\min r|\).
- Maximising expected wealth instead of expected log wealth: that always says "bet everything".

### Follow-ups an interviewer asks next
- Why do practitioners bet a fraction of Kelly? (\(\mu\) is estimated with error and the penalty is asymmetric; an
  overestimated edge puts you on the wrong side of the peak.)
- How does Kelly relate to mean-variance? (\(\log(1+x) \approx x - x^2/2\) gives \(E[fr] - \tfrac12 E[(fr)^2]\): Markowitz
  with risk aversion 1/2. It fails when third moments matter, as with option-like payoffs.)
- Several strategies at once? (\(f^* = \Sigma^{-1}\mu\); combine them first, then size the portfolio.)
- Probability of ever halving your wealth at full Kelly in the continuous model? (One half; in general
  \(P(\text{ever reach fraction } x) = x^{2/k - 1}\) when betting \(k\) times Kelly.)
