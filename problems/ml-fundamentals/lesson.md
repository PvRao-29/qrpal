## Why this matters
A quant researcher's daily work is prediction under noise: turn features into a forecast of returns that still
works on data it has never seen. The models are usually simple. What separates results that survive from those
that do not is the discipline around the model: how much it may fit, how it is validated, and whether the future
leaked into the past. Financial data make each of those harder than the textbook case: signals explain a
fraction of a percent of the variance, and consecutive rows are not independent.

## From zero

**Prediction versus explanation.** Classical regression asks whether a coefficient is real: standard errors and
t-statistics. Machine learning asks one question: how large is the error on **new** data? Everything in this
topic is judged out of sample.

**Loss, training error, test error.** A loss scores one miss; squared error \((y - \hat y)^2\) is the default.
*Training error* is the average loss on the rows used to fit, *test error* the average loss on fresh rows.
Fitting picks the parameters that make the training error small, so they have partly memorised the noise in
those rows, and the training error flatters the model. To read an error you need a baseline:
\(R^2 = 1 - \mathrm{SSE}/\mathrm{SST}\) compares the model's squared error with that of the best constant
forecast. Out of sample the constant must be fixed in advance (the training mean, or zero for returns), and
\(R^2\) is negative whenever the model loses to it.

**Bias and variance.** Imagine refitting the model on many independent training samples. At a new point \(x_0\)
the expected squared error splits into three parts:

$$E\big[(y_0 - \hat f(x_0))^2\big] = \underbrace{\sigma^2}_{\text{noise}} + \underbrace{\big(E\hat f(x_0) - f(x_0)\big)^2}_{\text{bias}^2} + \underbrace{\operatorname{Var}\big(\hat f(x_0)\big)}_{\text{variance}} .$$

Bias is how wrong the fit is on average; variance is how much it moves from sample to sample. Tiny example:
predict at \(x_0\) by averaging the targets of the \(k\) nearest training points. The noise in that average has
variance \(\sigma^2/k\), so a large \(k\) is stable, but its neighbours come from far away where the truth
differs: bias. \(k = 1\) is the opposite: zero training error, maximal variance.

**Overfitting and signal-to-noise.** A model overfits when extra flexibility lowers its training error and
raises its test error: it is fitting noise. A good daily return signal has a correlation of about 0.05 with the
outcome, an \(R^2\) of 0.25%. The other 99.75% of the variance is there to be fitted by mistake. In this regime
variance decides who wins, and the winning models are simple.

**Regularisation.** Restricting a model on purpose: accept a little bias to remove a lot of variance. The usual
form is a penalty of strength \(\lambda\) added to the loss.

- **Ridge** charges \(\lambda \sum_j b_j^2\). Every coefficient is pulled smoothly towards zero, hardest along
  the directions the data pin down worst. None becomes exactly zero.
- **Lasso** charges \(\lambda \sum_j |b_j|\). Some coefficients become exactly zero: it selects features.

\(\lambda\) is a *hyperparameter*: set before fitting, because the training loss always prefers \(\lambda = 0\).
A penalty compares coefficients with one another, so the features need a common scale first: standardise each
column to mean 0 and standard deviation 1.

**Gradient descent.** When no formula gives the minimiser, walk downhill:
\(b \leftarrow b - \text{lr}\cdot\nabla L(b)\), where the *learning rate* lr is the step size. On a one-dimensional
bowl \(L(b) = \tfrac12 a (b - b^\ast)^2\) the gradient is \(a(b - b^\ast)\), so each step multiplies the distance to
the minimum by \(1 - \text{lr}\cdot a\). A small lr creeps; \(\text{lr} = 1/a\) lands in one step; larger steps
overshoot, and beyond a threshold every step ends further away than it started. With many coefficients the same
happens along each direction of curvature, with one shared lr: the steepest direction limits the step and the
flattest sets the speed.

**Validation.** *Training* rows fit the parameters, *validation* rows choose the hyperparameters, and a *test*
set is touched once at the end. **K-fold cross-validation** recycles the data: cut it into \(K\) folds, fit on
\(K - 1\), score on the one held out, rotate, and average. Two rules keep it honest.

1. *Everything fitted is fitted on training rows only*: coefficients, but also scaler means and standard
   deviations, outlier limits and the list of selected features. Every number that goes into a feature must be
   computable at the moment of prediction.
2. *The rows must be exchangeable.* A time series is not: neighbouring days share information through
   autocorrelated targets and overlapping return windows. Shuffled K-fold puts tomorrow in the training set of
   today and rewards memorising neighbours. Use walk-forward splits (train on the past, test on the future) or
   K-fold with purging and an embargo (see the Backtesting topic).

**Why simple linear models are the default.** With so little signal, variance is the enemy, and a linear model
spends only \(p\) parameters. Its fit is a convex problem with one answer, cheap to refit daily, and its
coefficients can be sanity-checked. Flexible methods (trees, boosting, networks) must beat that baseline out of
sample, by a margin that survives the number of variants tried.

## The moves
1. **Name the baseline first** (zero, the training mean, yesterday's model) and quote errors relative to it.
2. **Split before you look.** Fix the training, validation and test periods, in time order, and fit every
   preprocessing step inside the training part.
3. **Count what you fitted.** Expect training error to understate test error by roughly \(2p/n\) of the noise
   variance.
4. **Tune by validation error.** When two settings are within noise of each other, take the simpler model.
5. **Read the two curves.** Training error high: underfitting. Training error low and validation error high:
   overfitting, so shrink, simplify or get more data.
6. **If the optimiser misbehaves, think curvature.** Rescale the features, then lower the step.

## Worked example
*You regress \(n = 250\) daily returns on \(p = 25\) candidate signals by least squares. Unknown to you, all 25 are
pure noise and the returns have variance \(\sigma^2\). What do you see in sample, and out of sample?*

Least squares projects the vector of returns onto the \(p\)-dimensional space spanned by the signals. For pure
noise each of those dimensions absorbs \(\sigma^2\) on average, so the residual sum of squares has expectation
\((n - p)\sigma^2\):

$$\text{training MSE} = \sigma^2\Big(1 - \frac pn\Big) = 0.9\,\sigma^2, \qquad R^2_{\text{in}} \approx \frac pn = 10\% .$$

Now draw new returns at the same signal values. The forecasts are fitted noise of total squared size
\(p\,\sigma^2\), and each new return adds its own \(\sigma^2\):

$$\text{test MSE} = \sigma^2\Big(1 + \frac pn\Big) = 1.1\,\sigma^2, \qquad R^2_{\text{out}} \approx -\frac pn = -10\% \ \text{against a forecast of zero.}$$

A 10% in-sample \(R^2\) was evidence of nothing, and the honest number is negative. The gap, \(2p\sigma^2/n\),
only closes with more rows per parameter (with 2,500 days it is \(\pm 1\%\)) or fewer effective parameters, which
is what shrinkage buys.

## Common traps
- **Preprocessing on the full data set**: standardising, winsorising or selecting features before the split.
- **Tuning on the test set**, then reporting that test error. It has become an optimistic validation error.
- **Shuffled K-fold on time series.** The score measures interpolation between neighbours, not forecasting.
- **Expecting \(R^2 \ge 0\).** Out of sample it is negative whenever the model loses to the baseline: routine
  in finance.
- **Judging by training error.** Nearest neighbours, deep trees and boosting can drive it to zero on pure noise.
- **Adding parameters when the problem is variance.** With weak signals more data helps; more flexibility hurts.

## Reading plan
1. MIT Quant Bible, §4.1 (Least Squares and Nearest Neighbors): the two extreme models, the \(n/k\) effective
   parameters of nearest neighbours, and the bias-variance comparison table.
2. MIT Quant Bible, §4.3 (Multivariate Regressions & Dimensionality Reduction): ridge, lasso, and the table
   comparing subset selection, ridge and lasso.
3. Max Dama on Automated Trading, §4.9 (Machine Learning): the "voodoo spectrum" and the case for time-varying
   linear models. Then §5.4 (Optimization): what an overfitted optimum looks like.
4. Palomar, Backtesting Portfolios: the slides on vanilla backtesting (training, cross-validation and test
   data), then k-fold cross-validation backtesting, leakage, and purging with an embargo.
5. Bester, Interview Primer, ch. 3.3 (Logistic regression), before the logistic problem.

Then work the problems in order, and run the drills until the level-3 cards stop surprising you.
