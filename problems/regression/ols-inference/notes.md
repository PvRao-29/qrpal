### The idea
Least squares is a projection: pick the point \(A b\) in the column space of \(A = [\,1 \mid X\,]\) closest to
\(y\). "Closest" means the residual is orthogonal to every column, and every number in the regression table
follows from that one condition plus a model for the errors.

### Derivation
Minimise \(S(b) = (y - Ab)^\top (y - Ab)\). The gradient is \(-2A^\top(y - Ab)\); setting it to zero gives the
normal equations

$$A^\top A\,\hat\beta = A^\top y \quad\Longrightarrow\quad \hat\beta = (A^\top A)^{-1} A^\top y.$$

Substitute \(y = A\beta + \varepsilon\): \(\hat\beta = \beta + (A^\top A)^{-1} A^\top \varepsilon\). Each assumption
now buys one thing:

- **Full column rank**: \(\hat\beta\) exists and is unique.
- **Exogeneity** \(E[\varepsilon \mid A] = 0\): \(E[\hat\beta] = \beta\).
- **Spherical errors** \(\mathrm{Var}(\varepsilon) = \sigma^2 I\): \(\mathrm{Var}(\hat\beta) = \sigma^2 (A^\top A)^{-1}\),
  and Gauss-Markov (best linear unbiased).
- **Normal errors**: \(t_j = \hat\beta_j/\mathrm{se}_j\) is exactly \(t_{n-p}\) under the null.

The residuals are \(e = (I - H)\varepsilon\) with \(H = A(A^\top A)^{-1}A^\top\), and
\(\mathrm{tr}(I - H) = n - p\), so \(E[\mathrm{RSS}] = \sigma^2 (n - p)\). That is why
\(\hat\sigma^2 = \mathrm{RSS}/(n - p)\).

For a prediction at \(a = [1, x_0]\): \(\mathrm{Var}(a^\top\hat\beta) = \sigma^2\, a^\top (A^\top A)^{-1} a = \sigma^2 h_0\).
A new observation adds its own noise: \(\sigma^2 (1 + h_0)\).

### Sanity checks
- One regressor: \(\mathrm{se}(\text{slope}) = \hat\sigma/\sqrt{S_{xx}}\). Five points: \(\sqrt{0.8/10} = 0.283\).
- At \(x_0 = \bar x\), \(h_0 = 1/n\), so `se_mean` \(= \hat\sigma/\sqrt n = 0.4\): the band is narrowest at the
  mean and widens like \((x_0 - \bar x)^2/S_{xx}\).
- Orthogonal columns make \(A^\top A\) diagonal: each coefficient is its own simple regression.
- `se_new` never drops below \(\hat\sigma\), however much data you have.

### Usual mistakes
- Dividing RSS by \(n\) or \(n - k\): the intercept is an estimated parameter too.
- Leaving out the column of ones, or putting it last.
- Not checking rank. A constant regressor is collinear with the intercept.
- Quoting `se_mean` when asked how far a single outcome can land from the forecast.

### Follow-ups an interviewer asks next
- Heteroskedastic errors? (\(\hat\beta\) stays unbiased; use the sandwich
  \((A^\top A)^{-1} A^\top \mathrm{diag}(e_i^2) A (A^\top A)^{-1}\).)
- Why is the t-statistic \(t_{n-p}\)? (\(\hat\beta\) is normal, \(\mathrm{RSS}/\sigma^2 \sim \chi^2_{n-p}\), and the
  two are independent.)
- A numerically safer route than the normal equations? (QR or SVD of \(A\): you avoid squaring the condition
  number.)
- Add a regressor orthogonal to all the others? (The other coefficients do not move; their standard errors
  change only through \(\hat\sigma^2\).)
