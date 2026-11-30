### The idea
Each martingale, stopped at \(\tau\), gives one linear equation in the joint moments of \((S_\tau, \tau)\). Because
\(S_\tau\) takes only two values, every mixed moment such as \(E[\tau S_\tau^2]\) splits into two unknowns,
\(T_A = E[\tau;\, S_\tau = a]\) and \(T_B = E[\tau;\, S_\tau = -b]\). With enough martingales the unknowns are pinned
down and \(E[\tau^2]\) follows. Nothing depends on the size of the barriers, so \(10^7\) costs the same as 3.

### Derivation: the fair walk
**Where the martingales come from.** \(E[e^{\theta X}] = \cosh\theta\), so \(e^{\theta S_n}/\cosh^n\theta\) is a
martingale for every \(\theta\), and so is each coefficient of its expansion in \(\theta\):

$$S_n, \qquad S_n^2 - n, \qquad S_n^3 - 3nS_n, \qquad S_n^4 - 6nS_n^2 + 3n^2 + 2n .$$

(Check the cubic directly: \(E[(S + X)^3 - 3(n+1)(S + X)] = S^3 + 3S - 3(n+1)S\).)

**Stop them.** With \(P_A = b/(a+b)\):
- \(S^2 - n\): \(T_A + T_B = ab\).
- \(S^3 - 3nS\): \(aT_A - bT_B = E[S_\tau^3]/3 = ab(a - b)/3\). So \(T_A = \frac{ab(a + 2b)}{3(a+b)}\) and
  \(E[\tau \mid \text{exit at } a] = a(a + 2b)/3\).
- Quartic: \(3E[\tau^2] = 6(a^2T_A + b^2T_B) - E[S_\tau^4] - 2E[\tau] = ab(a^2 + 3ab + b^2 - 2)\).

$$\operatorname{Var}(\tau) = \frac{ab\,(a^2 + b^2 - 2)}{3} .$$

### Derivation: with drift
Let \(\mu = p - q\), \(\sigma^2 = 4pq\), \(r = q/p\), \(\varphi(\theta) = pe^\theta + qe^{-\theta}\). The family
\(e^{\theta S_n}/\varphi(\theta)^n\) is still a martingale for every \(\theta\), but the polynomial coefficients at
\(\theta = 0\) now contain \(S_\tau - \mu\tau\), and each new one brings a higher power of \(\tau\). Use two expansion
points: \(\theta = 0\) and \(\theta^* = \ln r\), where \(\varphi = 1\).

- At \(\theta^*\): \(r^{S_n}\), so \(P_A = (1 - r^b)/(1 - r^{a+b})\).
- First derivative at 0: \(S_n - \mu n\), so \(\mu(T_A + T_B) = aP_A - bP_B\).
- First derivative at \(\theta^*\), where \(\varphi'(\theta^*) = q - p\): \(r^{S_n}(S_n + \mu n)\), so
  \(r^a(aP_A + \mu T_A) + r^{-b}(-bP_B + \mu T_B) = 0\). With the line above this gives \(T_A\) and \(T_B\).
- Second derivative at 0: \((S_n - \mu n)^2 - \sigma^2 n\), so \(E[D^2] = \sigma^2 E[\tau]\) for \(D = S_\tau - \mu\tau\).

Now \(\tau = (S_\tau - D)/\mu\), \(E[D] = 0\), \(\operatorname{Var}S_\tau = (a+b)^2P_AP_B\) and
\(\operatorname{Cov}(S_\tau, D) = (a + b)\,E[D;\, A]\) with \(E[D;\, A] = aP_A - \mu T_A\):

$$\operatorname{Var}(\tau) = \frac{\sigma^2 E[\tau] + (a+b)^2 P_AP_B - 2(a+b)(aP_A - \mu T_A)}{\mu^2},
\qquad aP_A - \mu T_A = \frac{2r^b\big(b(1 - r^a) - a r^a(1 - r^b)\big)}{(1 - r^{a+b})^2} .$$

Mirror so that \(p > 1/2\): then every power of \(r\) is below 1 and nothing overflows.

### Sanity checks
- \(a = b = 1\): \(\tau = 1\) and both formulas give 0. Symmetric fair walk: \(\tfrac23 a^2(a^2 - 1)\), so the standard
  deviation is about \(0.82\,a^2\), nearly as large as the mean \(a^2\).
- Drift towards a near barrier, far other barrier: \(\sigma^2 a/\mu^3\), the one-sided hitting variance (360 for
  \(a = 3\), \(p = 0.6\)).
- Near barrier against the drift (\(a = 10^7\), \(b = 3\), \(p = 0.6\)): exit low early (probability \(r^3 \approx 0.30\))
  or walk \(a/\mu = 5 \times 10^7\) steps, so \(\operatorname{Var} \approx (a/\mu)^2 P_AP_B \approx 5.2 \times 10^{14}\).
- Brownian limit: \(ab(a^2 + b^2)/(3\sigma^4)\). The \(-2\) is the lattice correction.

### Usual mistakes
- Using the symmetric answer with the half-width \((a+b)/2\) when the start is off-centre.
- Writing \(E[\tau S_\tau^2] = E[\tau]\,E[S_\tau^2]\). Exits at the far barrier take longer, so they are correlated.
- With drift, pushing on to cubic and quartic Wald identities: each one adds \(E[\tau^3]\), \(E[\tau^4]\), ...
- Computing \(r^a\) with \(r > 1\) and \(a = 10^7\).

### Follow-ups an interviewer asks next
- \(E[\tau \mid \text{exit at } a]\), fair walk? (\(a(a + 2b)/3\); the far exit takes longer on average.)
- The whole distribution? (Solve \(s\,\varphi(\theta) = 1\) for its two roots; stopping \(e^{\theta S_n}s^n\) at both gives
  two equations for \(E[s^\tau; A]\) and \(E[s^\tau; B]\).)
- One barrier only, fair walk? (\(\tau\) is finite, but \(E[\tau] = \infty\), so there is no variance to compute.)
