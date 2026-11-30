### The idea
Under the risk-neutral measure \(\ln S_T\) is normal with mean \(\ln S + (r - q - \tfrac12\sigma^2)T\) and variance
\(\sigma^2T\). A call is \(e^{-rT}E[(S_T - K)^+]\), which splits into an asset-or-nothing part and a cash-or-nothing part;
each is a normal tail probability. Every Greek then follows by differentiating, and most terms cancel because
\(Se^{-qT}\varphi(d_1) = Ke^{-rT}\varphi(d_2)\).

### Derivation
$$C = Se^{-qT}\Phi(d_1) - Ke^{-rT}\Phi(d_2),\qquad d_{1,2} = \frac{\ln(S/K) + (r - q \pm \tfrac12\sigma^2)T}{\sigma\sqrt T},$$
and \(P = Ke^{-rT}\Phi(-d_2) - Se^{-qT}\Phi(-d_1)\). Differentiating, with the identity above killing the
\(\partial d/\partial \cdot\) terms:
\(\Delta_C = e^{-qT}\Phi(d_1)\), \(\Delta_P = -e^{-qT}\Phi(-d_1)\), \(\Gamma = e^{-qT}\varphi(d_1)/(S\sigma\sqrt T)\),
\(\text{vega} = Se^{-qT}\varphi(d_1)\sqrt T\),
\(\Theta_C = -\dfrac{Se^{-qT}\varphi(d_1)\sigma}{2\sqrt T} - rKe^{-rT}\Phi(d_2) + qSe^{-qT}\Phi(d_1)\),
\(\rho_C = KTe^{-rT}\Phi(d_2)\). Second order: vanna \(= -e^{-qT}\varphi(d_1)d_2/\sigma\), volga \(= \text{vega}\,d_1d_2/\sigma\).

Numerically: \(\Phi(x) = \tfrac12\operatorname{erfc}(-x/\sqrt2)\). For a deep out-of-the-money call both terms are tiny and
close, and their difference keeps enough digits only if each \(\Phi\) is computed directly in the tail.

### Sanity checks
- ATM forward (\(K = F\)): \(C \approx 0.4\,Se^{-qT}\sigma\sqrt T\). For the textbook case that gives 8, against 10.45 because
  the strike is below the forward.
- Gamma and vega are the same for calls and puts (parity: the difference is linear in \(S\) and independent of
  \(\sigma\)). Delta differs by \(e^{-qT}\).
- \(\text{vega} = \Gamma S^2\sigma T\): long gamma is long vega for vanilla options.
- The BS equation ties them: \(\Theta + (r - q)S\Delta + \tfrac12\sigma^2S^2\Gamma = rV\).

### Usual mistakes
- Vega per vol point (divide by 100) or theta per day (divide by 365) when the spec says per unit.
- Theta as \(+\partial V/\partial T\).
- \(1 - \Phi(d)\) for a tail: at \(d = 9\) it is already exactly 0 in floating point.
- Dropping \(e^{-qT}\) from delta when the stock pays a yield.

### Follow-ups an interviewer asks next
- *Can theta be positive?* Yes: a deep in-the-money European put (and a deep ITM call with a high dividend
  yield); the \(rKe^{-rT}\) term beats the decay.
- *Where is gamma largest?* Near the money and close to expiry: it scales like \(1/(S\sigma\sqrt T)\).
- *What is the delta of an ATM call?* Slightly above \(\tfrac12\): \(\Phi(\tfrac12\sigma\sqrt T + (r-q)\sqrt T/\sigma)\).
