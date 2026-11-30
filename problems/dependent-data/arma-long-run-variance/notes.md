### The idea
The long-run variance is the variance "per observation" of a long sum, \(\lim n\,\mathrm{Var}(\bar x)\). For a linear
process \(x = \psi(L)\varepsilon\) the sum of the \(\psi\)-weights is all that survives: \(\Omega = \sigma^2\psi(1)^2\).
For an ARMA, \(\psi(L) = \theta(L)/\phi(L)\), so \(\Omega = \sigma^2\theta(1)^2/\phi(1)^2\). In the frequency domain this
is the spectral density at zero, times \(2\pi\): low-frequency power is what makes averages noisy.

### Derivation
Multiply \(x_t = \phi x_{t-1} + \varepsilon_t + \theta\varepsilon_{t-1}\) by \(x_t\) and by \(x_{t-1}\), using
\(E[x_t\varepsilon_t] = \sigma^2\) and \(E[x_t\varepsilon_{t-1}] = (\phi + \theta)\sigma^2\):
$$\gamma_0 = \phi\gamma_1 + \sigma^2\big(1 + \theta(\phi+\theta)\big), \qquad \gamma_1 = \phi\gamma_0 + \theta\sigma^2,$$
$$\gamma_0 = \sigma^2\frac{1 + 2\phi\theta + \theta^2}{1 - \phi^2}, \qquad \gamma_1 = \sigma^2\frac{(1 + \phi\theta)(\phi + \theta)}{1 - \phi^2}, \qquad \gamma_k = \phi^{k-1}\gamma_1 \ (k \ge 1).$$
Then \(\Omega = \gamma_0 + 2\gamma_1/(1-\phi) = \sigma^2(1+\theta)^2/(1-\phi)^2\) (a line of algebra, or read it off
\(\psi(1) = (1+\theta)/(1-\phi)\)). The spectral density is
$$f(\omega) = \frac{\sigma^2}{2\pi}\,\frac{|1 + \theta e^{-i\omega}|^2}{|1 - \phi e^{-i\omega}|^2} = \frac{\sigma^2}{2\pi}\,\frac{1 + 2\theta\cos\omega + \theta^2}{1 - 2\phi\cos\omega + \phi^2}.$$
For accuracy write \(1 - 2\phi\cos\omega + \phi^2 = (1-\phi)^2 + 4\phi\sin^2(\omega/2)\) when \(\phi \ge 0\) and
\((1+\phi)^2 - 4\phi\cos^2(\omega/2)\) when \(\phi < 0\): two non-negative terms.

**General ARMA.** \(\Omega = \sigma^2(1 + \sum\theta_j)^2/(1 - \sum\phi_j)^2\), valid when the AR part is stationary.
Test that with the step-down recursion: \(\kappa = \phi_p\); if \(|\kappa| \ge 1\) stop (not stationary); otherwise
replace the coefficients by \((\phi_j + \kappa\phi_{p-j})/(1 - \kappa^2)\), \(j < p\), and repeat. These \(\kappa\)'s are the
partial autocorrelations of the process; all inside \((-1, 1)\) is equivalent to every root outside the unit circle.

### Sanity checks
- \(\theta = -\phi\): the factors cancel, white noise, \(\Omega = \gamma_0 = \sigma^2\).
- \(\theta = -1\): \(\Omega = 0\). The series is a difference of something stationary, so its sum telescopes and
  \(\mathrm{Var}(\bar x) = O(1/n^2)\). Over-differencing a stationary series does this.
- \(\Omega/\gamma_0\) is the large-\(n\) "variance inflation" \(n/n_{\text{eff}}\); for an AR(1) it is
  \((1+\phi)/(1-\phi)\).
- \(\phi_1 = 1.2, \phi_2 = -0.5\) is stationary (complex roots of modulus \(\sqrt2\)); \(\phi_1 = 0.2, \phi_2 = 0.9\) is
  not (the coefficients sum to more than 1, so the polynomial is negative at \(z = 1\)).

### Usual mistakes
- \(\Omega = \gamma_0\): forgetting the autocovariances, the whole point.
- \(\gamma_1 = \phi\gamma_0\) for an ARMA (true only without the MA term).
- \(2\pi f(0)\) versus \(f(0)\): know the convention. Here \(f\) integrates to \(\gamma_0\) over \([-\pi, \pi]\).
- Testing stationarity coefficient by coefficient; or with a root finder when \(1 - \sum\phi\) and the step-down
  are exact and cheap.

### Follow-ups an interviewer asks next
- *Why is \(f(0)\) what a HAC estimator estimates?* \(\sum_k w_k\hat\gamma_k\) is a smoothed periodogram at frequency
  zero; the kernel \(w\) is a spectral window.
- *A strategy's daily P&L is MA(1) with \(\theta = -0.3\) (bid-ask bounce). Annualised Sharpe from \(\sqrt{252}\)
  scaling is too low or too high?* Too low: \(\Omega/\gamma_0 = 0.49/1.09 < 1\), so long-horizon variance is smaller
  than \(\sqrt{252}\) scaling implies.
- *What does \(\Omega\) look like as \(\phi \to 1\)?* It blows up like \(1/(1-\phi)^2\), much faster than \(\gamma_0\)
  (\(1/(1-\phi)\)): persistence matters more for averages than for single observations.
