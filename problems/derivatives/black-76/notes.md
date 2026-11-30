### The idea
Entering a futures contract costs nothing and its gains are paid daily, so under the risk-neutral measure the
futures price must have zero expected change: it is a martingale. If it is also lognormal, the option price is the
Black–Scholes formula with the forward in place of the spot and no drift term. Discounting enters once, on the
payoff, because the option premium (unlike the futures) is paid up front.

### Derivation
\(E[(F_T - K)^+]\) with \(\ln F_T \sim N(\ln F - \tfrac12\sigma^2T, \sigma^2T)\) is \(F\Phi(d_1) - K\Phi(d_2)\), with
\(d_{1,2} = [\ln(F/K) \pm \tfrac12\sigma^2T]/(\sigma\sqrt T)\). Multiply by \(e^{-rT}\). Parity: \(C - P = e^{-rT}(F - K)\).
Greeks in \(F\): \(\Delta = e^{-rT}\Phi(d_1)\), \(\Gamma = e^{-rT}\varphi(d_1)/(F\sigma\sqrt T)\), vega \(= e^{-rT}F\varphi(d_1)\sqrt T\).

Bachelier: \(F_T = F + sZ\), \(s = \sigma_N\sqrt T\), and \(E[(F + sZ - K)^+] = (F - K)\Phi(d) + s\varphi(d)\) with
\(d = (F - K)/s\) (integrate by parts, or note \(E[Z1\{Z > -d\}] = \varphi(d)\)).

### Sanity checks
- Black-76 with \(F = Se^{(r-q)T}\) is Black–Scholes exactly: the spot model with yield \(q\) has that forward.
- ATM: Black-76 \(\approx 0.4\,e^{-rT}F\sigma\sqrt T\); Bachelier ATM is exactly \(e^{-rT}\sigma_N\sqrt T/\sqrt{2\pi}\), and the two
  agree to first order when \(\sigma_N = F\sigma\).
- The futures delta at the money is about \(\tfrac12 e^{-rT}\), not \(\tfrac12\).

### Usual mistakes
- Growing \(F\) at the rate \(r\) as if it were a stock.
- Forgetting the \(e^{-rT}\) on the delta: a futures hedge needs \(e^{-rT}\Phi(d_1)\) contracts per option.
- Plugging a lognormal vol into Bachelier (or the reverse): the units differ (percent of price vs price).

### Follow-ups an interviewer asks next
- *Futures vs forwards?* With deterministic rates they have the same price; with stochastic rates correlated with
  the underlying they differ by a convexity adjustment.
- *Why does the lognormal model fail for rates near zero?* It cannot price a negative forward or a negative
  strike; the normal model can.
- *How do the two vols relate near the money?* \(\sigma_N \approx \sigma\sqrt{FK}\) to first order.
