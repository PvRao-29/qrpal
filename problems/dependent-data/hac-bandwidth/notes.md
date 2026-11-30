### The idea
\(\Omega\) is \(2\pi\) times the spectral density at zero, and a kernel estimator is a smoothed periodogram. A wide
bandwidth keeps more autocovariances (less bias from cutting them off, more noise from estimating them). The
bias is governed by how the kernel leaves 1 near \(x = 0\): \(1 - k(x) \approx k_q|x|^q\), so cutting costs about
\(k_q S^{-q}\sum_j|j|^q\gamma_j\); the variance grows like \(S/n\). Balancing the two gives \(S^* \propto n^{1/(2q+1)}\),
and the constant depends on the unknown \(\sum|j|^q\gamma_j/\sum\gamma_j\), which Andrews estimates from an AR(1).

### Derivation
For an AR(1), \(\gamma_j = \gamma_0\rho^{|j|}\), and with \(\sum_{j\ge1}\rho^j = \frac{\rho}{1-\rho}\),
\(\sum_{j\ge1} j\rho^j = \frac{\rho}{(1-\rho)^2}\), \(\sum_{j\ge1} j^2\rho^j = \frac{\rho(1+\rho)}{(1-\rho)^3}\):
$$\sum_j\gamma_j = \gamma_0\frac{1+\rho}{1-\rho}, \quad \sum_j|j|\gamma_j = \frac{2\gamma_0\rho}{(1-\rho)^2}, \quad \sum_j j^2\gamma_j = \frac{2\gamma_0\rho(1+\rho)}{(1-\rho)^3},$$
$$\alpha(1) = \frac{4\rho^2}{(1-\rho)^2(1+\rho)^2}, \qquad \alpha(2) = \frac{4\rho^2}{(1-\rho)^4}.$$
Then \(S^*_{\text{Bartlett}} = 1.1447(\alpha(1)n)^{1/3}\), \(S^*_{\text{Parzen}} = 2.6614(\alpha(2)n)^{1/5}\),
\(S^*_{\text{QS}} = 1.3221(\alpha(2)n)^{1/5}\). The constants are \(\big(q\,k_q^2/\int k^2\big)^{1/(2q+1)}\): Bartlett has
\(k_1 = 1\), \(\int k^2 = 2/3\), so \(c = 1.5^{1/3} = 1.1447\).

For the trend \(1, \dots, 5\): \(\hat\rho = 4/6\), \(\alpha(1) = 5.76\), \(S^* = 1.1447\cdot 28.8^{1/3} = 3.509\), so
lags 1, 2, 3 get weights 0.715, 0.430, 0.145.

### Sanity checks
- \(\hat\rho = 0\): \(S^* = 0\) and you are back to the i.i.d. variance.
- \(\rho = 0.5\), \(n = 1000\): Bartlett \(S^* = 1.1447(1.78\cdot1000)^{1/3} \approx 13.9\); at \(\rho = 0.9\) it is
  about 51. Persistence, not sample size, drives the bandwidth.
- Bartlett with \(S = L + 1\) is Newey–West with \(L\) lags; the common rule of thumb
  \(L = \lfloor 4(n/100)^{2/9}\rfloor\) is a fixed-rate alternative that ignores the data.
- All three kernels have non-negative Fourier transforms, so \(\hat\Omega \ge 0\) for any data. Flat weights (the
  truncated kernel, Hansen–Hodrick) do not.

### Usual mistakes
- Using \(L\) and \(S\) interchangeably: Newey–West's \(1 - j/(L+1)\) is \(k(j/S)\) with \(S = L + 1\).
- Stopping the QS sum at \(j < S\): its weights never vanish, so every lag enters.
- \(\alpha(1)\) with \((1-\rho)^4\) or \(\alpha(2)\) with \((1+\rho)^2\): redo the sums.
- Computing \(\sin a/a - \cos a\) at tiny \(a\) and losing half the digits; use the series \(k \approx 1 - a^2/10\).

### Follow-ups an interviewer asks next
- *Why \(n^{1/5}\) beats \(n^{1/3}\)?* A second-order kernel has bias \(O(S^{-2})\) instead of \(O(S^{-1})\), so the
  MSE falls like \(n^{-4/5}\) instead of \(n^{-2/3}\). QS is optimal among positive semi-definite kernels.
- *What if the series has a unit root?* \(\hat\rho \to 1\), \(\alpha\) explodes and so does \(S^*\): HAC inference
  breaks down; difference the series or use fixed-\(b\) asymptotics.
- *Small samples?* HAC t-statistics over-reject when the dependence is strong; prewhitening (fit an AR(1), apply the
  kernel to its residuals, recolour) helps, and so do fixed-\(b\) critical values.
