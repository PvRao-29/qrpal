## Why this matters
Regression is the tool you will use most. It turns a signal into a forecast (units of signal into units of
return), measures a beta or a hedge ratio, splits a P&L into factor exposures, and puts a t-statistic on the
question "is this effect real?". The mistakes that cost money are misreadings: a t-statistic inflated by
overlapping data, a coefficient that is really a proxy for something you left out, an \(R^2\) taken as proof
of anything.

## From zero

**Covariance and correlation.** For \(n\) pairs write \(S_{xy} = \sum (x_i - \bar x)(y_i - \bar y)\), and \(S_{xx}\),
\(S_{yy}\) likewise. The sample covariance is \(S_{xy}/(n-1)\) and has units (\(x\)-units times \(y\)-units). The
correlation \(r = S_{xy}/\sqrt{S_{xx} S_{yy}}\) has none and lies in \([-1, 1]\). Deviations from the mean ignore
shifts and scale with the unit: adding a constant changes neither number, and multiplying \(x\) by \(c\)
multiplies the covariance by \(c\) and leaves \(r\) alone, apart from the sign of \(c\).

**The line.** Least squares picks \(a\) and \(b\) to minimise \(\sum (y_i - a - b x_i)^2\). Setting the two
derivatives to zero gives

$$b = \frac{S_{xy}}{S_{xx}} = \frac{\mathrm{Cov}(x, y)}{\mathrm{Var}(x)} = r\,\frac{s_y}{s_x}, \qquad a = \bar y - b\,\bar x .$$

The line passes through the point of means. Tiny example: \(x = (0, 1, 2, 3)\), \(y = (1, 3, 2, 6)\). Then
\(\bar x = 1.5\), \(\bar y = 3\), \(S_{xy} = 7\), \(S_{xx} = 5\), \(S_{yy} = 14\), so \(b = 1.4\) and \(a = 0.9\).

**The normal equations.** Those two derivative conditions are statements about the residuals
\(e_i = y_i - a - b x_i\): \(\sum e_i = 0\) and \(\sum x_i e_i = 0\). In the example \(e = (0.1, 0.7, -1.7, 0.9)\);
check both. With several regressors, stack them and a column of ones into a matrix \(X\). The conditions become
\(X^\top (y - X\hat\beta) = 0\), so

$$\hat\beta = (X^\top X)^{-1} X^\top y .$$

Geometrically \(X\hat\beta\) is the **projection** of \(y\) onto the columns of \(X\): the closest point you can
reach, with a miss that is perpendicular to every column. One consequence to keep: the coefficient on a
regressor is the simple slope of \(y\) on the part of that regressor the others cannot explain.

**\(R^2\).** \(R^2 = 1 - \mathrm{RSS}/\mathrm{TSS}\), with \(\mathrm{RSS} = \sum e_i^2\) and \(\mathrm{TSS} = S_{yy}\): the share
of the variance of \(y\) that the fit accounts for, in sample. With one regressor \(R^2 = r^2\). In the example
that is \(49/70 = 0.7\), and \(\mathrm{RSS} = 14 \times 0.3 = 4.2\).

**Standard units.** Measure both variables in standard deviations from their means and the line becomes
\(\hat z_y = r\,z_x\). Since \(|r| \le 1\), the prediction is less extreme than the observation: **regression to
the mean**. What the line cannot explain has variance \((1 - r^2)\,s_y^2\), and for jointly normal data that
scatter is normal with the same variance at every \(x\).

**What each assumption buys.** Suppose the data really come from \(y = X\beta + \varepsilon\). Then
\(\hat\beta = \beta + (X^\top X)^{-1} X^\top \varepsilon\), and:

- linearly independent columns: \(\hat\beta\) exists and is unique;
- \(E[\varepsilon \mid X] = 0\) (exogeneity): \(\hat\beta\) is unbiased;
- errors with equal variance and no correlation, \(\mathrm{Var}(\varepsilon) = \sigma^2 I\):
  \(\mathrm{Var}(\hat\beta) = \sigma^2 (X^\top X)^{-1}\), and OLS is the best linear unbiased estimator (Gauss-Markov);
- normal errors: t and F tests are exact in small samples.

Break the second and the coefficients are biased. Break the third and the coefficients are fine but their
standard errors are wrong.

**Standard errors and t-statistics.** Estimate \(\sigma^2\) by \(\hat\sigma^2 = \mathrm{RSS}/(n - p)\), where \(p\)
counts every coefficient including the intercept. Then \(\mathrm{se}_j = \sqrt{\hat\sigma^2\,[(X^\top X)^{-1}]_{jj}}\)
and \(t_j = \hat\beta_j/\mathrm{se}_j\); \(|t| > 2\) is the usual bar. With one regressor
\(\mathrm{se}(b) = \hat\sigma/\sqrt{S_{xx}}\): a slope is pinned down by more data, more spread in \(x\) and less
noise. In the example \(\hat\sigma^2 = 4.2/2 = 2.1\), \(\mathrm{se}(b) = \sqrt{2.1/5} = 0.65\) and \(t = 2.16\).

## The moves
1. **Write the slope as covariance over variance** and ask what a change does to each. Multiply \(x\) by \(c\):
   the slope and its standard error divide by \(c\), while \(t\) and \(R^2\) stay put. Shift \(x\) or \(y\): only the
   intercept moves.
2. **Swap \(x\) and \(y\)** and you get a different line, with slope \(r\,s_x/s_y\). The two slopes multiply to
   \(r^2\), not to 1.
3. **For a coefficient, think "partial".** Add a regressor correlated with \(x\): the coefficient on \(x\) becomes
   its effect with the newcomer held fixed, and its standard error usually rises because less of \(x\) is left
   to learn from. Omit a relevant variable correlated with \(x\): the slope absorbs part of its effect, with sign
   (effect of the omitted variable) \(\times\) (its correlation with \(x\)).
4. **For a t-statistic, ask three things.** Did \(\hat\beta\) move, did \(\hat\sigma^2\) move, and did the amount
   of independent information move? Duplicate every row and the first two do not change, but the software
   counts twice the data, so the reported standard errors shrink for no reason.
5. **Ask which assumption broke.** Noise in \(x\) breaks exogeneity and pulls the slope towards zero; noise in
   \(y\) only widens the standard error. Unequal or correlated errors leave \(\hat\beta\) alone and spoil the
   standard errors.
6. **Check in standard units**: slope \(= r\), \(R^2 = r^2\).

## Worked example
You hold a stock and hedge it with index futures. Over 250 days the stock's daily return has standard
deviation 2%, the index's 1%, and their correlation is 0.8.

*Hedge ratio.* Regress stock on index: \(b = r\,s_y/s_x = 0.8 \times 2/1 = 1.6\). Short 1.6 of index per unit
of stock.

*What is left.* \(R^2 = 0.64\), so the hedged position keeps 36% of the variance: its standard deviation is
\(2\% \times \sqrt{0.36} = 1.2\%\). A correlation of 0.8 removes only 40% of the risk.

*How well is \(b\) known?* \(\mathrm{se}(b) = \dfrac{s_y}{s_x}\sqrt{\dfrac{1 - r^2}{n - 2}} = 2\sqrt{0.36/248} = 0.076\),
so \(t = 21\) and \(b = 1.6 \pm 0.15\).

*What if.* Quote the index return in percent instead of decimals: \(b\) falls by a factor of 100 and \(t\) is
still 21. Regress index on stock instead: the slope is \(0.8 \times 1/2 = 0.4\), not \(1/1.6 = 0.625\).

## Common traps
- **\(R^2\) is not a verdict.** It does not say the model is right, the effect causal, the fit good out of
  sample, or the signal profitable. A daily return forecast with an \(R^2\) of half a percent can be excellent,
  and two unrelated trending series can show 0.9. It never falls when you add a regressor, and it cannot be
  compared across different \(y\) variables or between fits with and without an intercept.
- **Significant is not large.** \(t\) grows like \(\sqrt n\): with enough data a useless effect has \(t = 5\).
- **Residuals average zero only if there is an intercept.**
- **Collinear regressors** make individual coefficients unstable while the fit and its forecasts stay fine.
- **Rows are not always information.** Overlapping returns and repeated observations make the textbook standard
  errors too small.
- **One point far out in \(x\)** can set the slope almost by itself.

## Reading plan
1. Bester, *Interview Primer*, ch. 3.2 (Simple linear regression): the slope as Cov/Var and as
   \(\rho\,s_y/s_x\), and \(R^2 = \rho^2\).
2. Bester, ch. 3.1 (Linear regression): 3.1.1 Assumptions, 3.1.2 If assumptions don't hold, 3.1.3 Significance
   tests, 3.1.5 Least squares. Then answer his questions 14, 31 and 35 aloud.
3. MIT Quant Bible, §4.2 (Regressions): the closed form, the hat matrix, the variance estimate and the t-test.
4. MIT Quant Bible, §4.4 (Brainteasers about Regression): the assumptions, the two regression lines, dependent
   features, doubled data.
5. MIT Quant Bible, §4.5 (The Econometrics Perspective): omitted variables bias, regression anatomy, the
   standard error of a slope.
6. Kolter & Do, *Linear Algebra Review*, §4.4 (Least Squares), with §3.9 (Range and Nullspace of a Matrix) for
   the projection formula.
7. Zhou, ch. 4.5 (Optimal hedge ratio), and Max Dama, §4.8 (Toolbox: regression as a conversion of units).
8. Before the last hard problem: MIT Quant Bible, §4.3 (Multivariate Regressions & Dimensionality Reduction) on
   regression by successive orthogonalisation, and Zhou, ch. 3.6 (QR decomposition).

Then work the problems in order, and run the drills until the level-3 cards stop surprising you.
