## Why this matters
Statistics taught you to compute an estimate and its standard error. This topic asks the next questions: how
good can any estimate be with this much data, which test squeezes the most power out of it, and do the
intervals and p-values you report really mean what they claim? A researcher who knows the answers can say when a
backtest is underpowered, when a robust estimator is worth its cost, and how much peeking has already spent.

## From zero

**Estimators are recipes.** Three common ways to build one. *Method of moments*: write the model's mean and
variance in terms of the parameters, set them equal to the sample's, solve. *Maximum likelihood*: pick the
parameter that makes the observed data most probable. *MAP*: maximise likelihood times a prior. For a coin with
\(k\) heads in \(n\) flips all three give \(k/n\) (MAP with a flat prior); they differ as soon as the model is richer.

**Bias, variance, MSE.** MSE = bias\(^2\) + variance. Unbiased is a constraint, not a virtue: shrinking an
estimate towards a sensible value adds a little bias and can remove a lot of variance.

**Fisher information.** The score is the derivative of the log-likelihood, \(s(\theta) = \partial_\theta\log f(x \mid \theta)\);
it has mean zero at the true \(\theta\). Its variance is the **Fisher information**

$$I(\theta) = E[s(\theta)^2] = -E[\partial_\theta^2\log f(x \mid \theta)].$$

It measures how sharply the data's probability reacts to a change in \(\theta\). Independent observations add their
information. Example: one Bernoulli\((p)\) has \(\log f = x\log p + (1-x)\log(1-p)\), score \((x - p)/(p(1-p))\),
so \(I(p) = 1/(p(1-p))\): a coin near 0 or 1 is very informative about \(p\).

**Cramér-Rao.** Any unbiased estimator of \(g(\theta)\) from \(n\) iid observations has variance at least
\(g'(\theta)^2/(nI(\theta))\). For the coin, \(\mathrm{Var}(\hat p) = p(1-p)/n\), exactly the bound: \(\hat p\) is efficient. The MLE
reaches the bound asymptotically in general, and its standard error is \(1/\sqrt{nI(\hat\theta)}\), or
\(1/\sqrt{-\ell''(\hat\theta)}\) with the **observed information**. With several parameters, \(I\) is a matrix and the bound
for one parameter is a diagonal entry of \(I^{-1}\), which is larger than \(1/I_{11}\) unless the parameters are
orthogonal: estimating a nuisance parameter costs precision.

**Efficiency.** Two consistent estimators can be compared by the ratio of their asymptotic variances: the ratio of
the sample sizes they need for the same precision. That number decides, for example, whether a robust estimator
is worth using on fat-tailed data.

**Sufficiency.** A statistic \(T\) is sufficient if the likelihood depends on the data only through \(T\)
(factorisation: \(f(x \mid \theta) = g(T(x), \theta)h(x)\)). In an **exponential family**
\(f(x) = h(x)e^{\eta T(x) - A(\eta)}\), the sum of \(T(x_i)\) is sufficient, \(A'(\eta) = E[T]\) and \(A''(\eta) = \mathrm{Var}(T)\).
**Rao-Blackwell**: conditioning any unbiased estimator on a sufficient statistic keeps it unbiased and never raises
its variance; if the statistic is also complete, the result is the best unbiased estimator.

**Tests.** A test has a **size** (probability of rejecting a true null, \(\alpha\)) and a **power** against each
alternative. **Neyman-Pearson**: between two simple hypotheses, the most powerful test of a given size rejects
where the likelihood ratio \(f_1/f_0\) is largest. For composite hypotheses use the generalised likelihood ratio:
**Wilks** says \(2\log\Lambda\) is approximately \(\chi^2\) with degrees of freedom equal to the number of constraints. The
**Wald** test uses the curvature at the MLE, the **score** test the slope at the null; all three agree for large
samples and can disagree for small ones.

**Intervals invert tests.** A 95% interval is the set of parameter values a level-5% test does not reject. Its
**coverage** is the probability, at a fixed true parameter, that the interval contains it: a property of the
procedure that can be computed, and checked against the label.

## The moves
1. Write the log-likelihood first. Score, information, MLE, LR statistic and standard errors all come from it.
2. Profile out what you can: solve for one parameter given the others in closed form, leaving a
   lower-dimensional (often monotone) equation.
3. Use information to bound before you estimate: \(1/(nI)\) tells you whether a target precision is possible at all.
4. For "best" questions, check the classical answers: NP (likelihood ratio ordering), Rao-Blackwell (condition on
   the sufficient statistic), minimum MSE (a quadratic in the shrinkage factor).
5. Turn probabilities about procedures into finite sums or one-dimensional integrals: coverage is a sum over the
   outcomes, peeking is a recursion over looks. Simulate only to check.
6. Work in logs, and use `log1p`, `expm1` and `erfc` on the side of the tail you are in. Tiny probabilities,
   huge \(n\) and nearly equal numbers are where answers silently go wrong.

## Worked example
Ten intervals have 30 events in total; model them as Poisson\((\lambda)\). Test \(\lambda_0 = 2\).

*Likelihood.* \(\ell(\lambda) = 30\log\lambda - 10\lambda + \text{const}\), so \(\hat\lambda = 3\), and the information is \(I(\lambda) = 1/\lambda\) per
interval (score \(x/\lambda - 1\), variance \(1/\lambda\)). The Cramér-Rao bound for \(\lambda\) is \(\lambda/10\), and \(\bar x\) attains it.

*Three tests of \(\lambda = 2\).*
- Wald: standard error at the MLE, \(\sqrt{3/10} = 0.548\); \(z = (3 - 2)/0.548 = 1.83\), two-sided \(p = 0.068\).
- Score: standard error at the null, \(\sqrt{2/10} = 0.447\); \(z = 2.24\), \(p = 0.025\).
- Likelihood ratio: \(2[\ell(3) - \ell(2)] = 2[30\log 1.5 - 10] = 4.33\); \(P(\chi^2_1 \ge 4.33) = 0.037\).

Same data, three verdicts at the 5% level. The score test uses the variance the null implies (smaller here), Wald
the variance the estimate implies; the LR test sits between and does not depend on how \(\lambda\) is parameterised.
With 300 events in 100 intervals all three would agree closely.

## Common traps
- Reading "unbiased" as "best". The minimum-MSE estimator is usually biased.
- Using the expected information of the full data when the data are coarsened, censored or rounded.
- Forgetting the nuisance parameter in a bound or a standard error.
- Counting Wilks' degrees of freedom as the size of the big model instead of the number of constraints, or using
  Wilks with a parameter on the boundary.
- "Significant at the expected effect" mistaken for 80% power, and one-sided quantiles in two-sided designs.
- Trusting a nominal 95% for the Wald interval near 0 or 1, or a 5% Type I error after several looks.
- `1 - Phi(z)`, `math.comb(n, k) * p**k`, `lgamma(a) - lgamma(b)` for huge arguments, `E[X^2] - E[X]^2`.

## Reading plan
1. The Statistics lesson in this app (likelihood, standard errors, tests), then its maximum-likelihood and
   exact-binomial-test problems.
2. Bester, *An Interview Primer for Quantitative Finance*, ch. 3.1.6 (Likelihood): writing and maximising a
   log-likelihood, checking the second-order conditions. Then ch. 3.3.1 (Significance tests): the Wald statistic and
   its chi-squared limit.
3. MIT Quant Bible, §3.2 (Confidence Intervals): the formal definition (coverage for every \(\theta\)) and the
   Bernoulli interval built by plugging \(\hat p\) into the variance, which is the Wald interval whose real coverage
   the Hard problem computes.

Then work the problems in order: Easy ones build estimators, Medium ones bound and test them, Hard ones check
what the textbook procedures really deliver.
