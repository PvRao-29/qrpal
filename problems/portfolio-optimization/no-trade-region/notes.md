### The idea
A proportional cost puts a kink in the objective at "don't trade". At a kink, optimality does not need a zero
derivative: it needs the derivative to change sign across it. Buying a little gains \(\mu - \gamma\sigma^2x\) in
risk-adjusted return and loses \(c_b\); selling a little gains \(-(\mu - \gamma\sigma^2x)\) and loses \(c_s\). If
neither is worth it, stay. That set of \(x\) is an interval around the target, and its width is set by the
costs over the curvature \(\gamma\sigma^2\).

### Derivation
With \(a = \gamma\sigma^2\), the right and left derivatives of \(U\) at \(y = x\) are \(\mu - ax - c_b\) and
\(\mu - ax + c_s\). No trade is optimal iff the first is \(\le 0\) and the second \(\ge 0\):

$$\frac{\mu - c_b}{\gamma\sigma^2} \le x \le \frac{\mu + c_s}{\gamma\sigma^2}.$$

Below the band, maximise the smooth buying branch: \(\mu - ay - c_b - k(y - x) = 0\), so

$$y = \frac{\mu - c_b + kx}{\gamma\sigma^2 + k} = \frac{a}{a + k}\,\text{lo} + \frac{k}{a + k}\,x ,$$

a weighted average of the band edge and where you are. With \(k = 0\) you trade exactly to the edge, never to
the target; with \(k > 0\) you cover the fraction \(a/(a + k)\) of the distance to the edge. Above the band,
replace \(-c_b\) by \(+c_s\).

### Sanity checks
- No costs: the band collapses to \(\mu/(\gamma\sigma^2)\), the frictionless (Merton) position.
- Only impact: partial adjustment to the target, \(y = (ax^* + kx)/(a + k)\) (0.25 in the test: halfway).
- The width \((c_b + c_s)/(\gamma\sigma^2)\) grows as risk or risk aversion falls: when holding the wrong
  position costs little in risk, it is not worth paying to fix it.
- Inside the band nothing changes when \(k\) changes; the band itself does not depend on \(k\).

### Usual mistakes
- Trading to the target (or to the middle of the band) instead of the nearest edge.
- Treating the cost as a penalty on the position \(|y|\) rather than on the trade \(|y - x|\).
- Setting the derivative to zero at the kink and concluding there is no solution.
- Forgetting that a negative \(\mu\) puts the band (and the target) on the short side.

### Follow-ups an interviewer asks next
- *Is the myopic band optimal over many periods?* No. With persistent forecasts the optimal band is wider (a
  trade's benefit lasts several periods, but so does the cost of getting it wrong); with fast-decaying
  forecasts you should also aim at a discounted average of future targets, not today's.
- *How does the width scale with costs in continuous time?* For a long horizon with proportional costs the
  half-width grows like the cube root of the cost for small costs (an asymptotic result for Merton's problem with
  proportional costs), not linearly as here.
- *Many assets?* The no-trade region is the set of \(x\) with \(|\mu_i - \gamma(\Sigma x)_i| \le c_i\) for every
  \(i\): a parallelepiped (not a box) in weight space, skewed by the correlations.
- *What does impact do to execution?* Quadratic costs make you split trades over time; see the turnover-penalty
  problem for the multi-asset version.
