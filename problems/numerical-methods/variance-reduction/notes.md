### The idea
Both tricks add something with known expectation that is correlated with the noise. Antithetics pair each draw
with its mirror image, so for a monotone \(f\) a high value is paired with a low one. A control variate
subtracts the sampling error of a quantity whose mean you know, scaled by how strongly it moves with \(f\).

### Derivation
**Antithetic.** With \(Y = \tfrac12(f(U) + f(1 - U))\) and \(1 - U\) also uniform,

$$\operatorname{Var} Y = \tfrac12\big(\operatorname{Var} f + \operatorname{Cov}(f(U), f(1 - U))\big)
= \tfrac12 \operatorname{Var} f\,(1 + \rho).$$

Plain Monte Carlo with the same two evaluations has variance \(\tfrac12 \operatorname{Var} f\), so the factor is
\(1/(1 + \rho)\). For monotone \(f\), \(f(U)\) and \(f(1 - U)\) move in opposite directions and \(\rho < 0\). For
\(f\) symmetric about \(\tfrac12\), \(\rho = 1\) and the factor is \(\tfrac12\). For linear \(f\), \(\rho = -1\):
\(Y\) is constant.

**Control.** \(\operatorname{Var}(f - \beta U) = \operatorname{Var} f - 2\beta \operatorname{Cov}(f, U) +
\beta^2 \operatorname{Var} U\), minimised at \(\beta^\* = \operatorname{Cov}(f, U)/\operatorname{Var} U\), where it
equals \(\operatorname{Var} f\,(1 - \rho_{fU}^2)\). The factor is \(1/(1 - \rho_{fU}^2)\), never below 1.
Estimating \(\beta\) from the sample turns the estimate into the intercept of a regression of \(y\) on
\(u - \tfrac12\): unbiased only asymptotically (a bias of order \(1/n\)), with variance inflated by about
\(n/(n - 2)\).

**Exact moments for \(u^2\).** \(\operatorname{Var} U^2 = \tfrac15 - \tfrac19 = \tfrac{4}{45}\); \(Y = u^2 - u +
\tfrac12\) has variance \(\tfrac{1}{180}\), giving \(\tfrac{16/180}{2/180} = 8\);
\(\operatorname{Cov}(U^2, U) = \tfrac14 - \tfrac16 = \tfrac1{12}\), so \(\rho^2 = \tfrac{1/144}{(4/45)(1/12)} =
\tfrac{15}{16}\) and the control factor is 16.

**Exponentials.** \(E e^{aU} = (e^a - 1)/a\), \(E e^{2aU} = (e^{2a} - 1)/2a\), \(E[e^{aU} e^{a(1 - U)}] = e^a\),
\(E[U e^{aU}] = e^a/a - (e^a - 1)/a^2\).

### Sanity checks
- \(e^U\): antithetic factor 30.9, control factor 61.4. The control wins here because \(e^u\) is nearly linear,
  and the control removes the linear part exactly; antithetics remove the odd part around \(\tfrac12\).
- Adding a constant to \(f\) changes neither factor.
- A factor of 30 means the same accuracy with 30 times fewer evaluations.

### Usual mistakes
- Counting an antithetic pair as one sample: the fair comparison is per evaluation of \(f\).
- Using antithetics on a symmetric payoff (a straddle on a symmetric model): they double the variance.
- Estimating \(\beta\) and the mean from the same small sample and calling the result unbiased.
- \(E f^2 - (E f)^2\) in floating point when \(E f \approx 10^6\): most digits cancel.

### Follow-ups an interviewer asks next
- A natural control variate for an Asian option? (The geometric-average Asian, which has a closed form under
  Black–Scholes; the correlation with the arithmetic one is above 0.99.)
- Several controls? (Multiple regression of \(y\) on all of them; the factor is \(1/(1 - R^2)\).)
- Antithetics with normals? (Pair \(Z\) with \(-Z\); same analysis with \(\rho = \operatorname{Corr}(f(Z), f(-Z))\).)
- What else reduces variance? (Stratification, importance sampling, conditional Monte Carlo, quasi-random
  sequences.)
