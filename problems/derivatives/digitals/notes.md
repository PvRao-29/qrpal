### The idea
A digital is the derivative of a call with respect to its strike: lowering the strike by \(dK\) adds \(dK\) to the
call's payoff exactly when it finishes in the money. So the digital is \(-\partial C/\partial K\), and a call spread
divided by its width is the finite-difference version of that derivative. Everything here is that one sentence:
the replication, its bias, and the smile correction.

### Derivation
- Cash digital: \(e^{-rT}Q(S_T > K) = e^{-rT}\Phi(d_2)\). Asset digital: under the stock numeraire \(S_T\) has drift
  \(r - q + \sigma^2\), so \(E[e^{-rT}S_T1\{S_T > K\}] = Se^{-qT}\Phi(d_1)\). Their combination
  \(Se^{-qT}\Phi(d_1) - K e^{-rT}\Phi(d_2)\) is the call.
- The spread pays \(\min(\max(S_T - K + \varepsilon, 0), \varepsilon)/\varepsilon\), which is 1 above \(K\), 0 below
  \(K - \varepsilon\) and a ramp in between: never less than the digital. Its price is
  \(\frac{1}{\varepsilon}\int_{K-\varepsilon}^{K} e^{-rT}Q(S_T > k)\,dk\), the average of the digital over the gap, which
  tends to \(e^{-rT}\Phi(d_2)\).
- Smile: \(C(K) = \text{BS}(K, \sigma(K))\), so \(-\dfrac{dC}{dK} = e^{-rT}\Phi(d_2) - \text{vega}\cdot\sigma'(K)\). Equity skew
  (\(\sigma' < 0\)) makes the digital worth more than the flat-vol formula says.

### Sanity checks
- ATM with \(r = q = 0\), \(\sigma = 0.2\), \(T = 1\): cash digital \(\Phi(-0.1) \approx 0.460\), below one half because the
  median of \(S_T\) is \(Se^{-\sigma^2T/2}\), below the strike.
- Deep in the money the cash digital tends to \(e^{-rT}\) (a bond), deep out it tends to 0 faster than any power.
- A skew of \(-0.002\) per unit strike with an ATM vega of 40 adds 0.08 to a digital worth 0.46: the smile matters at
  first order for digitals, at second order for vanillas.

### Usual mistakes
- Using \(\Phi(d_1)\) (the delta) as the probability of finishing in the money.
- Centring the spread on \(K\) and calling it a hedge: it no longer dominates the digital, so it is not a
  super-replication.
- Pricing the digital with the ATM vol or the strike's vol alone and ignoring the slope of the smile.
- Shrinking \(\varepsilon\) to \(10^{-12}\): the difference of two call prices loses all its digits.

### Follow-ups an interviewer asks next
- *Why do traders dislike short digitals near expiry?* Delta and gamma blow up at the strike (pin risk); the call
  spread caps them at \(1/\varepsilon\).
- *The put digital?* \(e^{-rT}\Phi(-d_2)\): a cash digital call plus put is a bond.
- *How does the asset digital relate to the delta?* \(Se^{-qT}\Phi(d_1)\) is \(S\) times the call delta: the call
  delta is the price, in shares, of the asset digital.
