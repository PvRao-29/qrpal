### The idea
Holding longer spreads one rebalance cost over more time but averages in staler, weaker alpha. \(g(H)\) is a
concave payoff minus a fixed cost, divided by time: it rises then falls. At the peak the marginal alpha
\(\alpha(H)\) equals the average \(g(H)\): stop holding when the next instant earns less than you are averaging.

### Derivation
- \(\int_0^H\alpha = \alpha_0\tau(1 - e^{-H/\tau})\). Setting \((Hg)' = g\): \(\alpha_0e^{-H/\tau} = g(H)\), which with
  \(x = H/\tau\), \(k = c/(\alpha_0\tau)\) becomes \((1 + x)e^{-x} = 1 - k\), i.e.
  $$x - \log(1 + x) = -\log(1 - k).$$
  The left side increases from 0, so there is one root for \(0 < k < 1\) (Lambert form:
  \(1 + x = -W_{-1}(-(1-k)/e)\)), and \(g^* = \alpha_0e^{-x}\). For \(k \ge 1\) even infinite holding cannot pay the cost.
- Numerics: for small \(x\), \(x - \log(1+x) \approx x^2/2\), so \(x \approx \sqrt{2k}\) and the subtraction loses
  digits; use the series. For \(k \to 1\), \(x \approx -\log(1-k) + \log(1 + x)\), large.
- Discrete: \(\sum_{l \le H}\alpha_0\rho^{l-1} = \alpha_0(1 - \rho^H)/(1 - \rho)\): the same shape with
  \(\tau' = -1/\log\rho\). The real-\(H\) function is unimodal (concave numerator, negative at 0), so the best integer
  is the floor or the ceiling of the real optimum.

### Sanity checks
- \(k = 1 - 2/e \approx 0.264\) puts the optimum at exactly \(H = \tau\), with \(g^* = \alpha_0/e\).
- Small costs: \(H^* \approx \tau\sqrt{2c/(\alpha_0\tau)} = \sqrt{2c\tau/\alpha_0}\): the square-root law of
  rebalancing. Halve the cost and you trade \(\sqrt 2\) times as often.
- \(\rho = 0.5\), \(c = 1\): \(g(2) = 0.5/2\) and \(g(3) = 0.75/3\) tie at 0.25.

### Usual mistakes
- Maximising total alpha per holding (always "hold forever") or ignoring the cost (always "rebalance constantly").
- Solving the first-order condition with a careless closed form and losing all digits for tiny costs.
- Searching integers up to an arbitrary cap.
- Charging the cost per unit time instead of per rebalance.

### Follow-ups an interviewer asks next
- *Partial rebalancing?* Trading only part of the way to the new target each day (an EMA of targets) is usually
  better than all-or-nothing every \(H\) days (see "Smoothing Against Turnover").
- *Where do \(\alpha_0\) and \(\tau\) come from?* An IC decay curve: the IC of today's signal against returns 1, 2, 3...
  days ahead, fitted to an exponential (see "Information Coefficient" in Time Series).
- *Overlapping portfolios?* Run \(H\) staggered books, one rebalanced each day: the same alpha and cost per unit of
  capital, with smoother turnover.
