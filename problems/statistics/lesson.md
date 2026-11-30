## Why this matters
Every number a researcher reports (a hit rate, a Sharpe ratio, a regression beta) comes from a finite
sample, and the first question is "how far from the truth could this be by luck alone?". Statistics is
the bookkeeping for that question: how much data a small edge needs, when a backtest is just noise, and
how hard to discount the best of many tries.

## From zero

**Population and sample.** The process generating your data has fixed, unknown parameters: a mean
\(\mu\), a standard deviation \(\sigma\), a success probability \(p\). A sample is \(n\) draws from it. An
**estimator** is a recipe that turns a sample into a guess at a parameter, such as the sample mean \(\bar x\).
The sample is random, so the estimate is too. The distribution of an estimator over hypothetical fresh
samples is its **sampling distribution**, and inference is about that distribution.

**Bias, variance, standard error.** The bias of an estimator \(\hat\theta\) is \(E[\hat\theta] - \theta\); its variance
measures how much it jumps between samples; mean squared error is bias\(^2 +\) variance. The standard
deviation of an estimator is its **standard error**. For the mean of \(n\) independent draws,

$$E[\bar x] = \mu, \qquad \mathrm{Var}(\bar x) = \frac{\sigma^2}{n}, \qquad \mathrm{se}(\bar x) = \frac{\sigma}{\sqrt n}.$$

With \(\sigma = 2\%\) a day, 100 days pin the mean down to \(\pm 0.2\%\); four times the data halves the error.
The two rules behind this are \(\mathrm{Var}(aX + b) = a^2\mathrm{Var}(X)\) and
\(\mathrm{Var}(X + Y) = \mathrm{Var}(X) + \mathrm{Var}(Y) + 2\,\mathrm{Cov}(X, Y)\), whose last term vanishes under independence.

**Why \(n - 1\).** You estimate the unknown \(\sigma^2\) with the sample variance
\(s^2 = \frac{1}{n-1}\sum (x_i - \bar x)^2\). The deviations are measured from \(\bar x\), the centre closest to
these particular points, so they come out slightly too small: their sum of squares averages
\((n-1)\sigma^2\), not \(n\sigma^2\). With two points, \(\sum (x_i - \bar x)^2 = (x_1 - x_2)^2/2\), whose expectation
is \(\sigma^2\): one \(\sigma^2\) from two points.

**Four models** for counts and waits.

| model | story | \(P\) or density | mean | variance |
|---|---|---|---|---|
| Binomial\((n, p)\) | successes in \(n\) trials | \(\binom nk p^k(1-p)^{n-k}\) | \(np\) | \(np(1-p)\) |
| Poisson\((\lambda)\) | rare events in an interval | \(e^{-\lambda}\lambda^k/k!\) | \(\lambda\) | \(\lambda\) |
| Geometric\((p)\) | trial of the first success | \((1-p)^{k-1}p\) | \(1/p\) | \((1-p)/p^2\) |
| Exponential\((\lambda)\) | wait for the first event | \(\lambda e^{-\lambda x}\) | \(1/\lambda\) | \(1/\lambda^2\) |

**Law of large numbers and central limit theorem.** The LLN says \(\bar x\) settles on \(\mu\) as \(n\) grows.
The CLT says how the remaining error behaves: whatever the shape of the individual draws (given a finite
variance), \(\bar x\) is approximately normal with mean \(\mu\) and standard deviation \(\sigma/\sqrt n\). A normal
variable lies within 1, 2 and 3 standard deviations of its mean about 68%, 95% and 99.7% of the time,
which is where "two standard errors" comes from.

**Confidence intervals.** So \(\bar x \pm 1.96\,s/\sqrt n\) is a 95% interval for \(\mu\). The 95% describes the
**procedure**: over many fresh samples, 95% of the intervals built this way contain \(\mu\). The interval is
the random object and \(\mu\) is fixed; any one interval either contains it or does not.

**Hypothesis tests and p-values.** Pick a null hypothesis \(H_0\) (say \(\mu = 0\)) and a statistic whose
distribution you know when \(H_0\) holds, typically \(t = \bar x/(s/\sqrt n)\). The **p-value** is the
probability, computed assuming \(H_0\), of a statistic at least as extreme as the one observed. A small
p-value says the data would be surprising if \(H_0\) were true. It is not the probability that \(H_0\) is
true, and it does not measure the size of the effect. Rejecting when \(p \le \alpha\) gives a
false-positive rate of \(\alpha\); the chance of detecting a real effect is the test's power.

**Likelihood.** The likelihood \(L(\theta)\) is the probability of the observed data, viewed as a function of
the parameter. The **maximum-likelihood estimate** is the \(\theta\) that maximises it. Example: counts
\(x_1, \dots, x_n\) from a Poisson with unknown \(\lambda\). The log-likelihood is
\(\sum_i (x_i\log\lambda - \lambda - \log x_i!)\); its derivative \(\sum_i x_i/\lambda - n\) vanishes at
\(\hat\lambda = \bar x\).

**Bayesian updating.** Give the parameter a prior distribution and update:
posterior \(\propto\) prior \(\times\) likelihood. A prior is **conjugate** when the posterior stays in the same
family. For the Poisson rate, a Gamma\((a, b)\) prior, density \(\propto \lambda^{a-1}e^{-b\lambda}\) with mean
\(a/b\), meets a likelihood \(\propto \lambda^{\sum x_i}e^{-n\lambda}\), so the posterior is
Gamma\((a + \sum x_i,\ b + n)\) with mean \((a + \sum x_i)/(b + n)\). The prior acts like \(b\) earlier
intervals containing \(a\) events, and the data gradually outvote it.

**Multiple testing.** A 5% test flags pure noise 5% of the time, *per test*. Run 20 tests on noise and you
expect one "discovery"; the chance of at least one is \(1 - 0.95^{20} = 64\%\). Either raise the bar for each
test (divide \(\alpha\) by the number of tests) or control the share of discoveries that are false, and
count every test you ran, not only the ones you kept.

## The moves
1. **Name the estimator and its sampling distribution**: mean, variance, approximate shape.
2. **Standard error first.** Most answers are "estimate \(\pm\) a few standard errors"; sample sizes come
   from setting a standard error against the effect you need to resolve.
3. **For a test**, state \(H_0\), find the statistic's distribution under it, then take the tail.
4. **For an estimator**, write the likelihood, take logs, differentiate, and check the boundary.
5. **Check independence.** Correlated observations carry less information than their count.
6. **Ask how many things were tried** before believing the best one.

## Worked example
A strategy's daily P&L over \(n = 64\) days has mean 0.5 and sample standard deviation 2.0 (basis points).
Is the mean really positive?

Standard error: \(2.0/\sqrt{64} = 0.25\). Statistic under \(H_0: \mu = 0\): \(t = 0.5/0.25 = 2.0\). Two-sided
p-value from the normal approximation: \(P(|Z| \ge 2) = 4.6\%\). 95% interval:
\(0.5 \pm 1.96 \times 0.25 = [0.01,\ 0.99]\). Zero is just outside the interval and the test just rejects at
5%: the same statement twice. You may say: were the true mean zero, a result this far from zero would
occur about one time in 22. You may not say: there is a 95.4% chance the strategy works.

Now the context. If this was the best of 10 strategies tried, the chance that at least one pure-noise
strategy shows \(|t| \ge 2\) is \(1 - 0.9545^{10} = 37\%\); holding the overall rate at 5% needs \(p \le 0.005\)
per test, about \(|t| \ge 2.8\). And if daily P&L is positively autocorrelated, the 64 days are worth fewer
than 64 independent ones, so the true standard error is above 0.25 and \(t\) is below 2.

## Common traps
- **Standard deviation versus standard error.** One describes a single observation, the other the
  average. Only the second shrinks with \(n\).
- **"There is a 95% chance \(\mu\) is in this interval."** The interval is random; \(\mu\) is not.
- **The p-value is not \(P(H_0 \mid \text{data})\)**, and \(1 - p\) is not the probability the effect is real.
- **Significant is not large**, and not significant is not zero: enough data makes a tiny effect
  significant; too little hides a big one.
- **Small \(n\).** With few points use Student's t: for 5 observations the 95% multiplier is 2.78, not 1.96.
- **Dependence.** Every \(\sqrt n\) formula assumes independent draws.

## Reading plan
1. MIT Quant Bible, §2.3 (Random Variables): the table of distributions. Then §2.2 for the variance rules
   (its line \(\mathrm{Var}(aX + b) = a^2\mathrm{Var}(X) + b\) has a stray \(+\,b\)).
2. MIT Quant Bible, §3.1 (LLN and CLT) and §3.2 (Confidence Intervals). Trust the formal definition in
   §3.2; the gloss above it (a 95% chance that the true parameter lies in the interval) is the loose
   reading this lesson warns about.
3. MIT Quant Bible, §4.5 (The Econometrics Perspective), statistics fundamentals: standard errors,
   t-statistics, comparing two sample means. Its sample variance divides by \(n\).
4. Bester, Interview Primer, question 8 (how estimates of a normal's mean and variance are distributed),
   then ch. 3.1.6 (Likelihood).
5. Max Dama on Automated Trading, §6.2 (Multiple Strategies): combining variances, spurious correlation.
6. Mosteller, problem 41 (The locomotive problem): the obvious estimator is biased.

Then work the problems in order and run the drills until the level-3 cards stop surprising you.
