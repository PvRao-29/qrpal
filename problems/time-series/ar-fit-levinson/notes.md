### The idea
The Yule-Walker matrix \(R_k = [g_{|i-j|}]\) is symmetric **and** constant along its diagonals, so reading it
backwards gives the same matrix. That means a solution read backwards solves the system with the right-hand side
read backwards. Mix the order-\((k-1)\) solution with its own reversal and only **one** new number, \(\kappa_k\), is
needed to solve order \(k\). That number is the partial autocorrelation, and computing all of them costs
\(O(p^2)\) in total.

### Derivation
Let \(a = (a_1, \dots, a_{k-1})\) solve order \(k-1\): \(\sum_j a_j g_{|i-j|} = g_i\) for \(i < k\). By the
symmetry, \(\tilde a = (a_{k-1}, \dots, a_1)\) solves it with right-hand side \(g_{k-i}\). Try
$$a^{(k)} = (a_1 - \kappa\,a_{k-1},\; \dots,\; a_{k-1} - \kappa\,a_1,\; \kappa).$$
Equations \(i < k\) give \(g_i - \kappa g_{k-i} + \kappa g_{k-i} = g_i\): satisfied for **any** \(\kappa\). Equation
\(k\) fixes it. With \(v_{k-1} = g_0 - \sum_j a_j g_j\) (the one-step prediction error variance, \(v_0 = g_0\)):

$$\kappa_k = \frac{g_k - \sum_{j=1}^{k-1} a_j\,g_{k-j}}{v_{k-1}}, \qquad a^{(k)}_j = a_j - \kappa_k\,a_{k-j}, \qquad v_k = v_{k-1}\,(1 - \kappa_k^2).$$

Each order costs \(O(k)\), so order \(p\) costs \(O(p^2)\), and the PACF is the list of \(\kappa_k\). For
`[1, 2, 3, 4, 5]`: \(g = (2, 0.8, -0.2)\), \(\kappa_1 = 0.4\), \(v_1 = 1.68\),
\(\kappa_2 = (-0.2 - 0.32)/1.68 = -13/42\), \(a_1 = 0.4(1 + 13/42) = 11/21\).

### Sanity checks
- **Identification.** An AR(\(p\)) has PACF zero beyond lag \(p\) and an ACF that decays; an MA(\(q\)) is the mirror
  image (ACF cuts off after \(q\), PACF decays, alternating in sign if \(\theta > 0\)). Under white noise both
  sample functions have standard error about \(1/\sqrt n\). In the hidden AR(2) test (\(0.5, 0.3\), \(n = 600\)) the
  PACF is \(0.71, 0.39\), then inside \(\pm 0.08\) for lags 3 to 10, while the ACF is still 0.19 at lag 10.
- **Always stationary.** With divisor \(n\), \(g\) is the autocovariance of the finite series padded with zeros,
  so every \(R_k\) is positive definite when \(g_0 > 0\). Then every \(v_k > 0\), every \(|\kappa_k| < 1\), and a
  polynomial whose step-down coefficients all lie in \((-1, 1)\) has its roots outside the unit circle. With
  divisor \(n - h\) this can fail and the fit can explode.
- AR(1): \(\kappa_1 = g_1/g_0 = \hat\phi\), the lag-1 autocorrelation; all later \(\kappa\) estimate 0.

### Usual mistakes
- Divisor \(n - h\), or a separate mean for each lag: no longer positive definite, no longer guaranteed stationary.
- Solving each order from scratch for the PACF: \(O(p^4)\).
- Index slips in \(a_j - \kappa\,a_{k-j}\) (it pairs coefficient \(j\) with coefficient \(k - j\)).
- Reading the ACF as the PACF: an AR(1) with \(\phi = 0.9\) has ACF 0.81 at lag 2 and PACF 0.

### Follow-ups an interviewer asks next
- When is OLS better? (Estimation in small samples or near a unit root: Yule-Walker shrinks toward zero more,
  because of the end effects and the \(1/n\) divisor. OLS, i.e. conditional MLE, is less biased; Burg's method keeps
  the Levinson structure with less bias.)
- How do you choose \(p\)? (Last PACF outside \(\pm 2/\sqrt n\), or minimise \(\mathrm{AIC}(k) = n\ln v_k + 2k\); the
  recursion hands you \(v_k\) for every order.)
- What is the innovation variance? (\(v_p = g_0\prod_{k \le p}(1 - \kappa_k^2)\): each lag removes a fraction
  \(\kappa_k^2\) of what is left.)
- Forecast? (\(\hat x_{t+1} = \bar x + \sum_j \phi_j (x_{t+1-j} - \bar x)\).)
