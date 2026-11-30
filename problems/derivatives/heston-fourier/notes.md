### The idea
Affine models have exponential-affine characteristic functions: \(\log\varphi\) is linear in the state \((\ln S, v)\) with
coefficients that solve Riccati ODEs, which for Heston have a closed form. A call price is a combination of two
probabilities, \(Q(S_T > K)\) under the risk-neutral measure and under the stock measure, and a probability is a
Fourier integral of a characteristic function (Gil-Pelaez). Under the stock measure the characteristic function is
\(\varphi(u - i)/\varphi(-i)\): tilting by \(S_T\) shifts the argument by \(-i\).

### Derivation
Gil-Pelaez: \(Q(X > k) = \tfrac12 + \tfrac1\pi\int_0^\infty\operatorname{Re}[e^{-iuk}\varphi_X(u)/(iu)]\,du\). With \(X = \ln S_T\) under \(Q\) this is \(P_2\);
under the measure with density \(S_T/E[S_T]\) it is \(P_1\). Then \(C = e^{-rT}E[S_T1\{S_T > K\}] - Ke^{-rT}Q(S_T > K)\).
The Riccati solution contains \(\ln\big((1 - ge^{-dT})/(1 - g)\big)\). In Heston's original form (with \(1/g\) and \(e^{+dT}\)) the
argument of the log winds around the origin as \(u\) grows, and the principal branch jumps, so the integrand is
discontinuous. In the form used here \(|ge^{-dT}| < 1\) along the real axis, the argument never crosses the negative
real axis, and the principal log is the continuous one (Albrecher, Mayer, Schoutens and Tistaert's "little trap").

### Sanity checks
- \(\sigma \to 0\), \(\rho = 0\): Black–Scholes with total variance \(\theta T + (v_0 - \theta)(1 - e^{-\kappa T})/\kappa\).
- \(\rho < 0\) gives a downward skew; larger \(\sigma\) gives more curvature (fatter tails).
- \(\varphi(0) = 1\) and \(\varphi(-i) = Se^{(r-q)T}\) (the forward): check both numerically.
- A second method (Lewis's single integral, or the Riccati ODEs solved numerically) agrees to \(10^{-9}\) or better.

### Usual mistakes
- The original form with a principal log at long maturities: errors of whole units in the price, with no warning.
- A fixed truncation such as \(u \le 100\): too short for small \(v_0T\) (slow decay), wasteful for long maturities.
- Fixed panels near \(u = 0\) when \(\sigma\) is large and \(T\) long: the characteristic function has singularities near the
  real axis there (moment explosion), and a fixed Gauss rule loses digits. Refine adaptively.
- Forgetting that \(P_1\) and \(P_2\) each carry an error of order the integration tolerance, multiplied by \(S\) and \(K\).

### Follow-ups an interviewer asks next
- *Faster?* Carr–Madan with an FFT prices a whole strip of strikes at once; COS expands the density in a cosine
  series and converges exponentially for smooth densities.
- *What does the Feller condition \(2\kappa\theta \ge \sigma^2\) do?* Keeps \(v\) away from 0; prices are fine either way, but
  simulation schemes struggle when it fails.
- *Why is Heston's short-dated smile too flat?* A diffusion for the variance cannot produce the steep short-maturity
  skew seen in markets; jumps (Bates) or rough volatility fix it.
