### The idea
The strategy is a renewal process: every leg is an independent copy of "travel from one band to the other", so the
long-run profit per unit time is the profit per leg over the expected leg length. The expected length is a
first-passage time of a diffusion, which satisfies a second-order ODE (backward equation). Its solution, after a
symmetry trick, is the imaginary error function, and the first-order condition for the best band is a one-line
equation in Dawson's function.

### Derivation
- **Scale.** With \(s = \sigma/\sqrt{2\kappa}\) (the stationary standard deviation), \(y = (x - \mu)/s\) and time
  measured in units of \(1/\kappa\), the process is \(dY = -Y\,dt + \sqrt2\,dW\), with generator \(f'' - yf'\).
- **Hitting time.** \(T(y) = E_y[\text{time to reach } b]\) solves \(T'' - yT' = -1\), \(T(b) = 0\), with \(T\) finite as
  \(y \to -\infty\). Multiply by \(e^{-y^2/2}\): \((T'e^{-y^2/2})' = -e^{-y^2/2}\), so
  \(T'(y) = -\sqrt{2\pi}\,e^{y^2/2}\Phi(y)\) and, with \(A = a/s\),
  \(T(-A) = \sqrt{2\pi}\int_{-A}^{A} e^{w^2/2}\Phi(w)\,dw\).
- **Symmetry.** Pair \(w\) with \(-w\): \(\Phi(w) + \Phi(-w) = 1\), so the integral is \(\int_0^A e^{w^2/2}dw\), and
  $$E[\tau_a] = \frac{\pi}{\kappa}\,\mathrm{erfi}(u), \qquad u = \frac{a\sqrt\kappa}{\sigma}.$$
- **Optimum.** With \(\hat c = c\sqrt\kappa/\sigma\), \(R'(a) = 0\) reads \(2\,\mathrm{erfi}(u) = (2u - \hat c)\tfrac{2}{\sqrt\pi}e^{u^2}\),
  i.e. \(u - F(u) = \hat c/2\) with Dawson's \(F\). Since \((u - F)' = 2uF > 0\) the root is unique, and substituting
  back, \(R^* = \sigma\sqrt{\kappa/\pi}\;e^{-u^{*2}}\).

### Sanity checks
- \(F(u) \approx u - \tfrac23u^3\) near 0, so for small costs \(u^* \approx (3\hat c/4)^{1/3}\): the band shrinks like
  \(c^{1/3}\), much slower than the cost.
- For large costs \(F(u) \approx 1/(2u)\), so \(u^* \approx \hat c/2 + 1/\hat c\): the band sits just beyond break-even
  \(a = c/2\).
- As \(c \to 0\), \(R^* \to \sigma\sqrt{\kappa/\pi}\), finite: each leg of a tiny band lasts a time of order \(a\), not
  \(a^2\), because the drift pulls the process back past the lower band many times.

### Usual mistakes
- Using the wrong boundary condition at \(-\infty\) (the general solution has a term that blows up there), or
  computing the time to reach the mean instead of the opposite band.
- Treating profit per trade as the objective: it is maximised by an infinitely wide band. The rate is what matters.
- Optimising over a grid of \(a\): fine for intuition, too coarse for \(10^{-8}\).
- Mixing units: \(a\) is in spread units; \(\kappa\) sets the clock.

### Follow-ups an interviewer asks next
- *Exit at the mean instead of the opposite band?* Then a round trip is entry at \(\mu - a\), exit at \(\mu\), wait to
  re-enter; the cycle time needs the passage \(\mu \to \mu \pm a\) too, and the trade earns \(a\) instead of \(2a\).
- *What about risk?* Maximising a Sharpe-like objective needs the variance of the leg length; the same ODE method
  gives the second moment.
- *Is the model right?* Parameters are estimated (see "OU by Maximum Likelihood"), \(\hat\kappa\) is biased upward in
  short samples, and the band is very sensitive to it.
