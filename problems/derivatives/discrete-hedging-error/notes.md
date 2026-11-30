### The idea
The hedging error is a sum of one-step errors, each the gap between the contract's change in value and the hedge's
gain over that step. Each one-step error has conditional mean zero (the price is a martingale and the hedge is a
martingale transform), so the errors are uncorrelated and their variances add. Each variance is of order
\((\sigma^2\Delta t)^2\), there are \(N\) of them, and \(N(\Delta t)^2 = T^2/N\): the standard deviation falls like \(1/\sqrt N\).
The power contract is chosen because its gamma does not depend on \(S\), which makes every moment exact.

### Derivation
With \(R = S_{i+1}/S_i\) and \(a = e^{\sigma^2\Delta t}\), the step error is \(e_i = S_i^2e^{\sigma^2\tau_{i+1}}(R^2 - 2aR + a)\) and
\(H = -\sum e_i\). Lognormal moments \(E[R^k] = a^{k(k-1)/2}\) give \(E[R^2 - 2aR + a] = 0\) and

$$m = E[(R^2 - 2aR + a)^2] = a^6 - 4a^4 + 4a^3 - a^2 = a^2x^2(2 + 4x + x^2),\quad x = e^{\sigma^2\Delta t} - 1.$$

With \(E[S_i^4] = S_0^4e^{6\sigma^2t_i}\) the sum is geometric:

$$\operatorname{Var}H = S_0^4\,m\,e^{2\sigma^2(T - \Delta t)}\,\frac{e^{4\sigma^2T} - 1}{e^{4\sigma^2\Delta t} - 1} \approx \frac{S_0^4\sigma^2T}{2N}\,e^{2\sigma^2T}\big(e^{4\sigma^2T} - 1\big).$$

### Sanity checks
- \(S_0 = 100\), \(\sigma = 20\%\), \(T = 1\): sd 625 with one rebalance, 61.3 with 100, 6.13 with \(10^4\): each factor of 100 in
  \(N\) buys a factor of 10.
- The contract is worth \(10^4e^{0.04} \approx 10{,}408\); a daily hedge still leaves an sd of about 39, 0.4% of the premium.
- For a vanilla option the same mechanism gives the rule of thumb sd \(\approx \sqrt{\pi/4}\,\text{vega}\,\sigma/\sqrt N\) (not
  exact: gamma varies with \(S\)).

### Usual mistakes
- Evaluating \(a^6 - 4a^4 + 4a^3 - a^2\) as written: at \(\sigma^2\Delta t = 10^{-11}\) every digit cancels and the answer is 0.
- Adding standard deviations instead of variances, or assuming independence without checking conditional means.
- Simulating: the question asks for the exact law, and a simulation's noise is itself \(1/\sqrt{\text{paths}}\).

### Follow-ups an interviewer asks next
- *Is the hedging error normal?* Approximately for large \(N\) (a sum of many small martingale increments), with fat
  tails from the path dependence of gamma.
- *What about transaction costs?* Each rebalance costs about half a spread times \(\Gamma S\,|\Delta S|\), so total cost grows
  like \(\sqrt N\) while the hedging error falls like \(1/\sqrt N\): there is an optimal frequency.
- *Does hedging at the right vol make the error mean zero?* Yes, the mean is zero only when the hedge uses the
  true vol; a wrong hedging vol adds a drift, as in the delta-hedging P&L problem.
