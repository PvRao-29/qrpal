## Why this matters
Almost every number a researcher reports is a nonlinear function of averages: a Sharpe ratio, a beta, P&L per
share, a volatility forecast. Its error bar comes either from large-sample theory (linearise, then use the CLT)
or from resampling (recompute it on perturbed data). Knowing both, and when each one lies, separates "the Sharpe
is 1.8" from "the Sharpe is 1.8, give or take 0.9, and that error bar is optimistic".

## From zero

**Limits and Slutsky.** The CLT says \(\sqrt n(\bar x - \mu)/\sigma\) is approximately \(N(0, 1)\). In practice \(\sigma\) is
unknown and you plug in \(s\). Slutsky's theorem makes that legal in the limit: if \(Z_n \to Z\) in distribution and
\(c_n \to c\) in probability (a constant), then \(c_n Z_n \to cZ\) and \(Z_n + c_n \to Z + c\). Since \(s \to \sigma\), the studentised
mean has the same normal limit. Slutsky says nothing about *how fast*: at small \(n\) the estimated \(s\) adds its
own noise, and the tails of the statistic are heavier than normal.

**The delta method.** If \(\hat\theta\) is approximately \(N(\theta, \tau^2/n)\) and \(g\) is differentiable, then
\(g(\hat\theta) \approx g(\theta) + g'(\theta)(\hat\theta - \theta)\), so \(g(\hat\theta)\) is approximately normal with standard error
\(|g'(\theta)|\,\tau/\sqrt n\). Example: the log of a mean has \(g' = 1/\mu\), so \(\mathrm{se}(\log\bar x) \approx \sigma/(\mu\sqrt n)\), the
coefficient of variation over \(\sqrt n\). With several means, the gradient meets their covariance matrix:
\(\mathrm{Var}\,g(\hat\theta) \approx \nabla g^\top\Sigma\,\nabla g/n\), and the covariances matter as much as the variances. A second-order
term, \(\tfrac12 g''(\theta)\,\mathrm{Var}(\hat\theta)\), gives the leading bias, of order \(1/n\).

**How good is "approximately normal"?** The CLT keeps two cumulants. The third one, the skewness, survives at
order \(1/\sqrt n\) and shifts probability from one tail to the other; the fourth enters at order \(1/n\). Expanding
the characteristic function in these small cumulants gives explicit corrections (Edgeworth) and, inverted,
corrected quantiles (Cornish-Fisher). For daily P&L with skewness \(-1\), a mean of 20 days is still visibly
skewed.

**Monte Carlo error.** A simulated price is an average of \(B\) independent payoffs, so its error is a standard
error: payoff standard deviation over \(\sqrt B\). Halving it costs four times the paths. The variance per path,
not the path count, is the lever: anything that lowers it (common random numbers, control variates) is worth as
much as many more paths.

**The jackknife.** Recompute the statistic \(n\) times, leaving out one point each time. The spread and the average
of those \(n\) values, each scaled by \(n - 1\), estimate the statistic's standard error and bias. It is cheap,
deterministic and, for smooth statistics, agrees with the delta method to first order, with no derivatives.

**The bootstrap.** The **plug-in principle**: whatever you would compute by sampling from the true distribution
\(F\), compute by sampling from the empirical distribution \(\hat F\) instead. A bootstrap resample is \(n\) draws with
replacement from your \(n\) observations; the bootstrap distribution of a statistic is its law over all \(n^n\)
equally likely resamples. You usually approximate it with \(B\) random resamples, so there are two errors: the
bootstrap's own (using \(\hat F\) for \(F\)) and Monte Carlo error (finite \(B\)). Only the second shrinks as \(B\) grows.

**Bootstrap intervals.** The percentile interval reads the interval straight off the quantiles of the
bootstrap distribution. The basic interval instead treats the bootstrap *errors* \(\theta^* - \hat\theta\) as stand-ins for
the real error \(\hat\theta - \theta\) and solves for \(\theta\). BCa adjusts the percentile levels for median bias and for a
standard error that changes with the parameter. They agree when the bootstrap distribution is symmetric and
centred, and disagree most for skewed statistics at small \(n\).

**Randomisation tests.** If, under the null, some rearrangement of the data leaves its distribution unchanged
(swapping group labels for exchangeable samples, flipping signs for differences symmetric about zero), then
the observed arrangement is one draw from all of them, equally likely. The exact p-value is a count: the share
of rearrangements whose statistic is at least as extreme, ties included. No normality needed.

**Where resampling fails.** The bootstrap needs a statistic that is a smooth function of \(\hat F\) and a parameter
inside the support. Extremes (the maximum, extreme quantiles), parameters on a boundary, infinite variances and
dependent data resampled as if independent all break it, and more resamples never help.

## The moves
1. **Linearise.** Write the statistic as \(g\)(averages), take the gradient, and form \(\nabla g^\top\Sigma\nabla g/n\). Keep the
   covariance terms. Equivalently, find the influence function and take its variance over \(n\).
2. **Find a pivot with a known law.** For normal data the studentised mean is exactly Student \(t\); when an exact
   law exists, coverage is a computation, not a simulation.
3. **Size the simulation from the variance.** \(B = (z\,\sigma/\varepsilon)^2\); then look for a way to lower \(\sigma\).
4. **Count instead of listing.** Resamples that differ only in order give the same statistic: group them by
   counts and weight by multinomial coefficients. Permutation and sign-flip p-values depend on a subset only
   through a sum: count subsets by their sum.
5. **Turn an order statistic into a binomial count.** "The \(k\)-th smallest resampled value is at most \(v\)" is "at
   least \(k\) of the \(n\) draws are at most \(v\)".
6. **Resample the unit that is independent.** Days for a single strategy, the same days for two strategies
   compared with each other, blocks of days when there is autocorrelation.
7. **Check the approximation against an exact case.** Gamma data for a skewed mean, normal data for the \(t\),
   uniform data for an extreme.

## Worked example
A signal is right on 220 of 400 trades, \(\hat p = 0.55\). You want a 95% interval for the log-odds
\(\lambda = \log\frac{p}{1-p}\), the quantity a logistic model works with.

Delta method: \(\mathrm{se}(\hat p) = \sqrt{0.55 \times 0.45/400} = 0.02487\), and \(g(p) = \log\frac{p}{1-p}\) has
\(g'(p) = \frac{1}{p(1-p)} = 4.0404\). So \(\mathrm{se}(\hat\lambda) \approx 4.0404 \times 0.02487 = 0.1005\), which is \(1/\sqrt{n\hat p(1-\hat p)} = 1/\sqrt{99}\).
With \(\hat\lambda = \log(0.55/0.45) = 0.2007\) the interval is \(0.2007 \pm 1.96 \times 0.1005 = [0.0037,\ 0.3977]\).

Mapping back through \(p = 1/(1 + e^{-\lambda})\) gives \([0.5009,\ 0.5981]\) for \(p\), against \(0.55 \pm 0.0487 = [0.5013,\ 0.5987]\)
from the direct Wald interval. They nearly agree here, because \(\hat p\) is far from 0 and 1. Near the edges they
do not: the log-odds interval always maps back inside \((0, 1)\), and the direct one can leave it. Intervals
built on a scale where the estimate is closer to normal, then transformed back, behave better; the
percentile and BCa bootstrap intervals get this for free, because they respect monotone transformations.

Is 0.55 a real edge? The interval for \(\lambda\) excludes 0, but only just: a two-sided \(z\) of 2.0. One parameter
tried once, fine; the best of twenty signals, no.

## Common traps
- Dropping the covariance in a delta-method variance. A ratio whose numerator and denominator move together is
  much more precise than either part.
- Using \(z\) critical values at small \(n\) and calling the interval 95%.
- Computing variances as \(\overline{x^2} - \bar x^2\) for data at a large level, or \(1 - (1 - p)^n\) for tiny \(p\) and huge \(n\).
- Weighting distinct resamples equally (they are not equally likely), or merging equal values (the bootstrap
  draws observations, not values).
- Bootstrapping two strategies with different indices, which destroys their correlation.
- Shuffling a time series and calling it a null distribution: it destroys autocorrelation and volatility
  clustering along with whatever signal you meant to test.
- Trusting the jackknife for a median or the bootstrap for a maximum.

## Reading plan
1. The Statistics lesson in this app (standard errors, the CLT, intervals), then the Estimation lesson.
2. MIT Quant Bible, §3.1 (LLN and CLT) and §3.2 (Confidence Intervals): the plug-in step for the variance in an
   interval, justified there by Slutsky's theorem.
3. Max Dama on Automated Trading, §6.2 (Multiple Strategies): resampling a P&L history to gauge how unstable a
   covariance estimate is. What it describes is closer to subsampling, and choosing the value nearest zero is a
   shrinkage decision layered on top, not part of the bootstrap.
4. Palomar, *Backtesting Portfolios*: "Multiple randomized backtesting" and "Backtesting with synthetic data",
   where resampling history meets backtesting, and why naive shuffling throws away time structure.

Then work the problems in order: the Easy ones linearise and count, the Medium ones compute exact coverage,
exact bootstrap laws and exact randomisation tests, and the Hard ones find where the approximations break.
