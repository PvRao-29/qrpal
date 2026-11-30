---
title: Maximum Likelihood by Hand
difficulty: Easy
order: 4
minutes: 10
tags: maximum likelihood, estimation, bias
refs: Bester, Interview Primer, ch. 3.1.6 (Likelihood) and question 8; Max Dama on Automated Trading, §3.3 (Retention of Coursework)
---
The **likelihood** of a parameter value is the probability (or probability density) of the data you actually
saw, computed as if that value were the truth. The **maximum-likelihood estimate** (MLE) is the parameter
value that makes the observed data most probable. For independent observations the likelihood is a product,
so work with its logarithm, which is a sum and peaks at the same place.

Find the MLE for three families.

1. **Bernoulli.** Each \(x_i\) is 0 or 1, and \(P(x_i = 1) = p\). Return \(\hat p\).
2. **Exponential.** Each \(x_i > 0\) has density \(\lambda e^{-\lambda x}\). Return \(\hat\lambda\) (the rate, not
   the mean).
3. **Normal.** Each \(x_i\) has density \(\frac{1}{\sigma\sqrt{2\pi}}\exp\!\big(-\frac{(x - \mu)^2}{2\sigma^2}\big)\).
   Return \([\hat\mu,\ \hat\sigma^2]\), maximising over both parameters at once. The second entry is a
   **variance**, and the value the likelihood picks **divides by \(n\)**, not by \(n - 1\).

```
mle_bernoulli(xs: list) -> float
mle_exponential(xs: list) -> float
mle_normal(xs: list) -> list        # [mu_hat, sigma2_hat]
```

Each returns `None` for an empty list.

### Example
```
mle_bernoulli([1, 0, 1, 1])       -> 0.75
mle_exponential([0.5, 1.5, 4.0])  -> 0.5
mle_normal([2, 4, 4, 6])          -> [4.0, 2.0]     # the n - 1 sample variance would be 2.6667
```

### Follow-up: the log-likelihood itself, and a maximum with no flat spot
**(a)** Return the normal log-likelihood of the data at a given \(\mu\) and \(\sigma\) (a standard deviation,
not a variance): the sum over the observations of the natural log of the density above.

```
normal_loglik(xs: list, mu: float, sigma: float) -> float
```

```
normal_loglik([0], 0, 1)                -> -0.9189385     # -0.5 * log(2 pi)
normal_loglik([2, 4, 4, 6], 4, 2)       -> -7.4483428
normal_loglik([2, 4, 4, 6], 4, 2 ** 0.5) -> -7.0620485    # at the MLE: nothing beats this
```

**(b)** The data are independent draws from the uniform distribution on \([0, \theta]\), whose density is
\(1/\theta\) on that interval and zero outside it. Return the MLE of \(\theta\). Write the likelihood as a
function of \(\theta\) and look at it before you differentiate anything.

```
mle_uniform_width(xs: list) -> float
```

```
mle_uniform_width([0.2, 0.9, 0.5]) -> 0.9
```

Return `None` for an empty list.

### Constraints
- Lists hold at most 200 values. Bernoulli data are 0s and 1s; exponential and uniform data are positive.
- If every value passed to `mle_normal` is the same (including a single value), the formula gives
  \(\hat\sigma^2 = 0\); return it as `0.0`.
- `normal_loglik` is called with at least one value and \(\sigma > 0\).
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you write a likelihood from a density, take logs, differentiate and solve, without being told the
  answer is "the average"?
- Do you know that the MLE of a variance divides by \(n\) and is therefore biased, and by how much?
- Do you check where the maximum sits before reaching for a derivative?
