### The idea
Realised variance is what a delta-hedged option position earns, but weighted by gamma, which moves with the stock.
The one contract whose dollar gamma \(\tfrac12\Gamma S^2\) is constant is the log contract, paying \(\ln S_T\). So a
delta-hedged log contract earns exactly the realised variance, whatever the path. And any smooth payoff is a
static strip of options weighted by its second derivative: for \(\ln S\) that is \(1/K^2\). The fair variance is
therefore a model-free weighted sum of option prices.

### Derivation
Itô: \(d\ln S_t = dS_t/S_t - \tfrac12\sigma_t^2dt\), so \(\int_0^T\sigma_t^2dt = 2\int_0^T dS_t/S_t - 2\ln(S_T/S_0)\). Under \(Q\) the
first integral has expectation \(rT\) (financing), so the fair variance is \(-\tfrac{2}{T}E[\ln(S_T/F)]\). Carr–Madan around
\(K_*\):

$$-\ln\frac{S_T}{K_*} = -\frac{S_T - K_*}{K_*} + \int_0^{K_*}\frac{(K - S_T)^+}{K^2}dK + \int_{K_*}^\infty\frac{(S_T - K)^+}{K^2}dK.$$

Taking \(e^{-rT}E\) and rearranging, \(T\sigma^2_{fair} = 2e^{rT}\big[\int_0^{K_*}\tfrac{P}{K^2}dK + \int_{K_*}^\infty\tfrac{C}{K^2}dK\big] - 2\big(\tfrac{F}{K_*} - 1 - \ln\tfrac{F}{K_*}\big)\), and
the last bracket is \(\tfrac12(F/K_* - 1)^2\) to second order. The rule is a midpoint-type quadrature of the integrals.

### Sanity checks
- Flat 20% quotes on a wide, fine grid give 0.0400 (to a few parts in \(10^4\)).
- With a downward skew the strip weights the expensive low-strike puts by \(1/K^2\): the fair variance sits above the
  ATM vol squared. A variance swap strike is usually a few vol points over ATM for an index.
- Truncating the strip at the last quoted strikes always biases the strike **down** (the integrand is positive).

### Usual mistakes
- Weights \(1/K\) instead of \(1/K^2\), or in-the-money options in the strip (they double count the forward).
- Forgetting the \(e^{rT}\) (the strip is valued today, the payoff is at \(T\)).
- Treating vega notional as variance notional: one vol point on a 20% strike is worth about \(N_{vega}\), not
  \(N_{var}\).
- Subtracting the sample mean in realised variance when the contract says not to.

### Follow-ups an interviewer asks next
- *Vol swap?* \(E[\sqrt{V}] \le \sqrt{E[V]}\) (Jensen): the fair vol strike is below the square root of the variance strike,
  by roughly \(\operatorname{Var}(V)/(8E[V]^{3/2})\).
- *What breaks the replication?* Jumps: with jumps the log contract earns realised variance plus a jump term, and
  the strip prices the jump contribution differently (\(2(e^J - 1 - J)\) rather than \(J^2\)).
- *Why is a variance swap convex in vol?* Its payoff is linear in variance, i.e. quadratic in vol: big vol
  spikes pay disproportionately, which is why sellers charge a premium.
