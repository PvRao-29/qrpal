### The idea
A Monte Carlo price is \(E[g(S_T(\theta, Z))]\). There are two places to put the derivative. **Pathwise:** keep the
random number \(Z\) and differentiate the payoff through \(S_T\), which needs the payoff to be continuous in \(\theta\).
**Likelihood ratio:** write the price as \(\int g(x)f_\theta(x)\,dx\) and differentiate the density, which needs nothing
of the payoff, only a known density. Both are unbiased where valid, and both reuse the pricing paths: no bumping,
no re-simulation, no finite-difference bias.

### Derivation
With \(S_T = S\exp\big((r - q - \tfrac12\sigma^2)T + \sigma\sqrt T Z\big)\): \(\partial S_T/\partial S = S_T/S\) and
\(\partial S_T/\partial\sigma = S_T(\sqrt T Z - \sigma T)\). For the call, \(\partial(S_T - K)^+ = 1\{S_T > K\}\partial S_T\), giving the pathwise
estimators. The lognormal log-density, with \(x - m = \sigma\sqrt T Z\), has scores

$$\partial_S\log f = \frac{Z}{S\sigma\sqrt T},\qquad \partial_\sigma\log f = \frac{Z^2 - 1}{\sigma} - \sqrt T Z,$$

and the LR estimators are \(e^{-rT}(S_T - K)^+\) times these. For a digital the payoff jumps, the pathwise derivative is 0
almost surely and its expectation is wrong; the LR estimator \(e^{-rT}1\{S_T > K\}Z/(S\sigma\sqrt T)\) is fine.

### Sanity checks
- On 20,000 stratified normals, ATM: pathwise delta 0.53980 (exact 0.53983), LR delta 0.53976; vega within 0.1%.
- Standard errors at the money with \(\sigma\sqrt T = 0.2\): LR about twice the pathwise for delta, three to four times for
  vega. As \(\sigma\sqrt T \to 0\) the LR score blows up like \(1/(\sigma\sqrt T)\).
- The LR digital delta converges to \(e^{-rT}\varphi(d_2)/(S\sigma\sqrt T)\).

### Usual mistakes
- Using the pathwise method on a digital or barrier payoff and reporting a delta of zero.
- Forgetting the \(-\sigma T\) term in \(\partial S_T/\partial\sigma\) (it comes from the \(-\tfrac12\sigma^2T\) drift).
- Bump-and-revalue with fresh random numbers: the difference of two noisy estimates divided by a small bump is
  pure noise. With common random numbers it works, at the price of bias and of extra pricing runs.

### Follow-ups an interviewer asks next
- *Gamma by Monte Carlo?* Pathwise fails (the delta's payoff jumps); mix: LR on the pathwise delta, or pathwise on
  the LR delta.
- *Path-dependent options?* LR needs the joint density of the whole path (fine for GBM steps, hard for complex
  models); pathwise needs the payoff's derivative along the path (adjoint/AAD makes it cheap for many Greeks at once).
- *How do you get the best of both?* Smooth the payoff near the discontinuity and use pathwise, or split the payoff
  into a smooth part (pathwise) and a jump part (LR).
