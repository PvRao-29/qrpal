---
title: Two Coins, Hidden Labels
difficulty: Hard
order: 15
minutes: 45
tags: expectation-maximisation, maximum likelihood, mixture, bayesian
refs: Bester, Interview Primer, ch. 3.1.6 (Likelihood); MIT Quant Bible, §2.1 (Conditional Probability and Bayes' Theorem); Max Dama on Automated Trading, §3.3 (Retention of Coursework)
---
There are two coins, A and B, with unknown head probabilities \(\theta_A\) and \(\theta_B\). The data come in
**sessions**. For each session someone picks one of the coins, **each with probability \(\tfrac12\)**, flips it
`flips[i]` times and writes down the number of heads, `heads[i]`. They do not write down which coin it was.

If the coin labels were known, the maximum-likelihood estimate of each \(\theta\) would be that coin's heads
divided by its flips. They are not, so alternate between two steps, starting from the given values of
\(\theta_A\) and \(\theta_B\). One **iteration** is one E-step followed by one M-step:

- **E-step.** For every session, compute its *responsibility* \(r_i\): the posterior probability that it used
  coin A, given its head count and the **current** \(\theta_A, \theta_B\) (Bayes' rule with the prior
  \(\tfrac12\) and the binomial likelihood of the count under each coin).
- **M-step.** Re-estimate both coins as if session \(i\) belonged to coin A with fractional weight \(r_i\) and
  to coin B with weight \(1 - r_i\): the new \(\theta_A\) is the \(r\)-weighted heads over the \(r\)-weighted
  flips, and the new \(\theta_B\) uses the weights \(1 - r_i\). Both updates use the same responsibilities.

Return \([\theta_A, \theta_B]\) after **exactly** `iterations` iterations (zero iterations returns the
starting values).

```
em_two_coins(heads: list, flips: list, theta_a: float, theta_b: float, iterations: int) -> list
```

### Example
```
heads, flips = [5, 9, 8, 4, 7], [10, 10, 10, 10, 10]
em_two_coins(heads, flips, 0.6, 0.5, 1)   -> [0.7130122, 0.5813393]
em_two_coins(heads, flips, 0.6, 0.5, 10)  -> [0.7967441, 0.5196587]
```

In the first iteration the session with 9 heads gets \(r = 0.805\) (it looks like the better coin), the one
with 4 heads gets \(r = 0.352\), and the two estimates move apart.

### The catch
Some tests have thousands of flips per session. Then \(\theta^{h}(1-\theta)^{n-h}\) underflows to zero for
both coins and the posterior becomes \(0/0\). The posterior only depends on the *ratio* of the two
likelihoods; compute it from logarithms.

A second regime is also tested: one coin explains **every** session far better than the other. The other coin's
responsibilities are then all astronomically small, yet its update is a ratio of weighted sums and is perfectly
well defined (with a single session it is just that session's \(h/n\)). Return it; a division by zero is a wrong
answer.

### Follow-up: is it getting better, and an unknown mix
**(a)** Return the log-likelihood of the observed data: the natural log of the probability of the recorded
head counts, with each session's count being binomial under its coin (**include** the binomial coefficient)
and each coin having probability \(\tfrac12\):

$$\ell(\theta_A, \theta_B) = \sum_i \log\Big(\tfrac12\tbinom{n_i}{h_i}\theta_A^{h_i}(1-\theta_A)^{n_i-h_i} + \tfrac12\tbinom{n_i}{h_i}\theta_B^{h_i}(1-\theta_B)^{n_i-h_i}\Big).$$

```
em_log_likelihood(heads: list, flips: list, theta_a: float, theta_b: float) -> float
```

```
em_log_likelihood([1], [2], 0.5, 0.5)           -> -0.6931472
em_log_likelihood(heads, flips, 0.6, 0.5)       -> -11.3205866      # the five sessions above, at the start
em_log_likelihood(heads, flips, 0.713012, 0.581339) -> -10.0859826  # after one iteration: higher
```

An EM iteration never lowers this number. It must also survive thousands of flips
(`math.log(math.comb(n, h))` is fine for large \(n\)).

**(b)** Now the coins are not equally likely: coin A is picked with unknown probability \(w\). The E-step
uses the current \(w\) as the prior, and the M-step also sets the new \(w\) to the average responsibility.
Return \([\theta_A, \theta_B, w]\) after exactly `iterations` iterations from the given start.

```
em_two_coins_weighted(heads: list, flips: list, theta_a: float, theta_b: float, weight_a: float, iterations: int) -> list
```

```
em_two_coins_weighted(heads, flips, 0.6, 0.5, 0.5, 1) -> [0.7130122, 0.5813393, 0.5973946]
```

### Constraints
- 1 to 200 sessions; \(1 \le\) `flips[i]` \(\le 5000\); \(0 \le\) `heads[i]` \(\le\) `flips[i]`;
  \(0 \le\) `iterations` \(\le 50\).
- Starting values are strictly between 0 and 1. The test data keep every estimate strictly between 0 and 1
  at every iteration and never leave a coin with zero total responsibility, so a correct solution meets no
  logarithm of zero and no division by zero.
- Estimates are checked to a relative tolerance of \(10^{-6}\), the log-likelihood to \(10^{-9}\).

### What the interviewer is probing
- Can you turn "which coin was it?" into a posterior probability and then into a weighted estimate, without
  a library?
- Do you compute the posterior stably, and know which constants cancel in it (and which do not cancel in the
  likelihood)?
- Can you say what the procedure guarantees (the likelihood never falls) and what it does not (the global
  maximum, or which coin gets called A)?
