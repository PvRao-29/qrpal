### The idea
Differentiate a call price in its strike. Once: the payoff's slope in \(K\) is \(-1\{S_T > K\}\), so \(C'(K)\) is minus the
discounted probability of finishing above \(K\). Twice: the slope of an indicator is a point mass, so \(C''(K)\) is the
discounted density at \(K\). Every option price is therefore a statement about the risk-neutral distribution, and a
smile is a distribution that is not lognormal.

### Derivation
\(C(K) = e^{-rT}\int_K^\infty (s - K)f(s)\,ds\), so \(C'(K) = -e^{-rT}\int_K^\infty f = -e^{-rT}Q(S_T > K)\) and
\(C''(K) = e^{-rT}f(K)\). On a grid, the quadratic through three quotes has

$$C'' = \frac{2}{h_1 + h_2}\Big(\frac{C_{i+1} - C_i}{h_2} - \frac{C_i - C_{i-1}}{h_1}\Big),\qquad
C' = \frac{h_1^2(C_{i+1} - C_i) + h_2^2(C_i - C_{i-1})}{h_1h_2(h_1 + h_2)}.$$

The second line is the derivative at the middle point, not the average of the two slopes (they differ when
\(h_1 \ne h_2\)). A butterfly with weights \(\tfrac{1}{h_1}, -(\tfrac{1}{h_1} + \tfrac{1}{h_2}), \tfrac{1}{h_2}\) costs \(\tfrac{h_1 + h_2}{2}C''\):
the discounted probability of landing near \(K_i\).

### Sanity checks
- Black–Scholes quotes on a 1-wide grid reproduce the lognormal density to about \(10^{-4}\) relative (the error is
  \(O(h^2)\)).
- The density estimates times their widths sum to about 1, and \(\sum_i K_if_iw_i \approx F\): the strip prices a bond and
  the forward, which is a check on the quotes' consistency.
- A concave triple (middle quote too high) gives a negative density: a butterfly with negative price, free money.

### Usual mistakes
- Forgetting the \(e^{rT}\): the second derivative is the *discounted* density.
- Even-grid formulas on an uneven grid.
- Differentiating noisy quotes directly: errors of size \(\epsilon\) become density errors of size \(\epsilon/h^2\). In practice you
  first fit a smooth, arbitrage-free smile (in implied vol), then differentiate the fit.
- Reading \(-C'(K)\) without the discount factor as the probability.

### Follow-ups an interviewer asks next
- *How does a downward skew show up?* A fatter left tail and a thinner right tail than the lognormal with the ATM
  vol.
- *What about beyond the last strike?* The tails are unobserved; extrapolate with a parametric tail and check that
  the mass and the forward still come out right.
- *Why does the digital price depend on the smile slope?* Because \(Q(S_T > K)\) is the strike derivative of the market
  call price, which includes \(\partial\sigma/\partial K\).
