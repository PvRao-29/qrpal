### The idea
Price everything in units of asset 2. In those units asset 2 is worth exactly 1 forever, asset 1 is worth the
ratio \(X = S_1/S_2\), and the payoff \((S_1 - S_2)^+\) becomes \(S_2(X - 1)^+\): \(S_2\) shares of a call on \(X\) with strike 1.
Under the measure that makes asset-2-denominated prices martingales, \(X\) is a driftless lognormal (after the
dividend adjustment), and the interest rate never appears because both legs are risky assets financed the same way.

### Derivation
\(d\ln X = \dots + \sigma_1dW_1 - \sigma_2dW_2\), whose variance rate is \(\sigma^2 = \sigma_1^2 + \sigma_2^2 - 2\rho\sigma_1\sigma_2\). With
yields, the tradable versions are \(S_ie^{-q_i(T - t)}\), so

$$V = S_1e^{-q_1T}\Phi(d_1) - S_2e^{-q_2T}\Phi(d_2),\quad d_{1,2} = \frac{\ln\big(S_1e^{-q_1T}/(S_2e^{-q_2T})\big) \pm \tfrac12\sigma^2T}{\sigma\sqrt T}.$$

This is Black–Scholes with spot \(S_1e^{-q_1T}\), "strike" \(S_2e^{-q_2T}\) and zero rate. \(V\) is homogeneous of degree one in
\((S_1, S_2)\), so \(V = S_1\partial_1V + S_2\partial_2V\) and the deltas are the two \(\Phi\) terms.

### Sanity checks
- Equal spots and vols with \(\rho = \tfrac12\): the ratio vol equals each vol, and the price is the ATM call at \(r = 0\).
- \(\rho = 1\), equal vols: the ratio never moves, so the option is worth its (forward) intrinsic value.
- \(\sigma_2 = 0\), \(q_2 = r\): asset 2 is a bond and Margrabe becomes Black–Scholes.
- Parity: \(V(1 \text{ for } 2) - V(2 \text{ for } 1) = S_1e^{-q_1T} - S_2e^{-q_2T}\).

### Usual mistakes
- Adding vols, or using \(\sigma_1^2 + \sigma_2^2 + 2\rho\sigma_1\sigma_2\) (the vol of the product, not the ratio).
- Discounting with \(r\) somewhere: the rate cancels.
- Dividing by \(\sigma\) when \(\rho = 1\) and the vols are equal.

### Follow-ups an interviewer asks next
- *A spread option \((S_1 - S_2 - K)^+\)?* No closed form; Kirk's approximation treats \(S_2 + K\) as one lognormal asset.
- *What happens to the value as \(\rho\) rises?* It falls: the ratio is less volatile. Long an exchange option is
  short correlation.
- *Where does this show up in practice?* Outperformance options, stock-for-stock merger terms, the cheapest-to-
  deliver option in bond futures, and the choice between two fuels in a power plant.
