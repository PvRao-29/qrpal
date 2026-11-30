### The idea
The return shock \(u_t\) is partly the predictor's own shock: \(u_t = \gamma v_t + e_t\) with \(\gamma = \sigma_{uv}/\sigma_v^2\)
and \(e_t\) unrelated to the predictor. Since \(v_t = x_t - \theta - \rho x_{t-1}\), the return equation secretly
contains \(x_t\), and regressing on \(x_{t-1}\) alone loads that hidden \(x_t\) term through \(\hat\rho\). Every error in
\(\hat\rho\) is passed on to \(\hat\beta\), multiplied by \(\gamma\).

### Derivation
Substitute:
$$r_t = (\alpha - \gamma\theta) + (\beta - \gamma\rho)\,x_{t-1} + \gamma\,x_t + e_t.$$
The OLS slope on \([1, x_{t-1}]\) is linear in the dependent variable. The slope of \(x_{t-1}\) on itself is 1, the
slope of \(x_t\) on \(x_{t-1}\) is \(\hat\rho\) by definition, and the slope of \(e_t\) on \(x_{t-1}\) has mean 0 given the
whole \(x\) path (the \(e\)'s are independent of it). So
$$\hat\beta = (\beta - \gamma\rho) + \gamma\hat\rho + \text{(mean-zero noise)}, \qquad E[\hat\beta - \beta] = \gamma\,E[\hat\rho - \rho]\ \ \text{exactly}.$$
With Kendall, \(E[\hat\beta - \beta] \approx -\gamma(1 + 3\rho)/T\). The same algebra on data is the omitted-variable
identity \(\hat\beta = b + \hat\gamma\hat\rho\), where \(b\) and \(\hat\gamma\) are the coefficients of \(r_t\) on
\([1, x_{t-1}, x_t]\) (and \(\hat\gamma\) equals the residual-on-residual slope, by Frisch–Waugh–Lovell).

**Part 2.** The identity reduces the problem to \(E[\hat\rho]\): enumerate the \(2^T\) shock paths (half of them, by the
symmetry \(v \to -v\), which maps \(x \to -x\) and leaves \(\hat\rho\) alone), average \(\hat\rho\), multiply by \(\gamma\). The
\(e\)'s never need to be enumerated. For \(T = 2\) the fit is exact through two points and
\(\hat\rho = \rho - 1 + v_1v_2\), so the bias is \(-\gamma\).

### Sanity checks
- \(\gamma = 0\) (shocks uncorrelated): no bias, whatever \(\rho\).
- Yield-type predictors have \(\gamma < 0\) and \(\hat\rho\) biased down, so \(\hat\beta\) is biased **up**: toward finding
  predictability. With \(\rho = 0.9\), \(\gamma = -0.9\), \(T = 60\) the first-order bias is \(+0.056\).
- In the \(\pm1\) model with \(\rho = 0\), the exact \(E[\hat\rho]\) comes out as \(-1/(T-1)\) for every \(T\) from 2 to 18, close
  to Kendall's \(-1/T\). For persistent \(\rho\) and short \(T\) the exact bias is larger than first order: at
  \(\rho = 0.9\), \(T = 7\) Kendall gives \(-0.53\) for \(\hat\rho\), the exact value is \(-0.55\).

### Usual mistakes
- "The regressor is predetermined, so OLS is unbiased." Predetermined is not strictly exogenous: \(u_t\) is
  correlated with future \(x\)'s, and OLS needs the whole regressor path independent of the errors.
- Using \(\sigma_{uv}/(\sigma_u\sigma_v)\) (a correlation) for \(\gamma\): it is a regression coefficient, \(\sigma_{uv}/\sigma_v^2\).
- Using \(-2\rho/T\) (the bias without an intercept) when the regression has one.
- Subtracting the correction instead of adding it: \(\hat\beta_c = \hat\beta - \widehat{\text{bias}} = \hat\beta + \hat\gamma(1 + 3\hat\rho)/T\).

### Follow-ups an interviewer asks next
- *What about the t-statistic?* Its distribution is shifted as well, so a "2" is not 5% significance. Stambaugh's
  correction, Amihud and Hurvich's augmented regression (regress on \(x_{t-1}\) and the bias-corrected residual
  \(\hat v^c_t\)) or a bootstrap under the null give honest tests.
- *Does it get better with long-horizon returns?* No: overlapping long-horizon regressions inherit the bias, which
  grows with the horizon, and add the overlapping-observations problem on top.
- *Where else does this show up?* Any regression of returns on a lagged persistent state variable whose innovations
  move with returns: valuation ratios, interest-rate spreads, a slow-moving signal built from prices.
