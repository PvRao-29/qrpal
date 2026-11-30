---
title: Four Distributions
difficulty: Easy
order: 2
minutes: 10
tags: binomial, poisson, exponential, distributions
refs: MIT Quant Bible, §2.3 (Random Variables); Zhou, ch. 4.4 (Discrete and continuous distributions); Mosteller, problem 4 (Trials until first success)
---
Four models cover most counting and waiting questions. Each comes with a one-line story; turn each story
into a probability.

1. **Binomial.** \(n\) independent trials, each a success with probability \(p\). Return the probability of
   exactly \(k\) successes (which is 0 when \(k > n\)).
2. **Poisson.** Events arrive independently at an average of \(\lambda\) per interval; equivalently, the
   limit of the binomial with \(n \to \infty\) trials and success probability \(\lambda/n\). Return the
   probability of exactly \(k\) events in one interval.
3. **Geometric.** Independent trials with success probability \(p\). Return the probability that the
   **first success comes on trial \(k\)**, counting from \(k = 1\).
4. **Exponential.** The waiting time \(X\) until the first event when events arrive at rate \(\lambda\) per
   unit time (so the mean wait is \(1/\lambda\)). Return the **survival** probability \(P(X > t)\).

```
binomial_pmf(n: int, k: int, p: float) -> float
poisson_pmf(lam: float, k: int) -> float
geometric_pmf(p: float, k: int) -> float
exponential_survival(lam: float, t: float) -> float
```

### Example
```
binomial_pmf(10, 3, 0.5)     -> 0.1171875      # 120 / 1024
poisson_pmf(3, 2)            -> 0.2240418      # 4.5 e^-3
geometric_pmf(1/6, 3)        -> 0.1157407      # 25 / 216: first six on the third roll
exponential_survival(0.5, 2) -> 0.3678794      # 1 / e
```

### Follow-up: the Poisson shortcut, and waiting that does not age
**(a)** The Poisson with \(\lambda = np\) is the standard stand-in for a binomial with small \(p\). Return
how far off it is at \(k\): the binomial probability **minus** its Poisson approximation.

```
poisson_approx_error(n: int, p: float, k: int) -> float
```

```
poisson_approx_error(100, 0.02, 2) -> 0.0027433     # 0.27341 against 0.27067: fine
poisson_approx_error(10, 0.5, 5)   -> 0.0706264     # 0.24609 against 0.17547: p is not small
```

**(b)** A component has an exponential lifetime with rate \(\lambda\) and has already survived to age \(s\).
Return the probability that it survives a further \(t\): \(P(X > s + t \mid X > s)\).

```
exp_conditional_survival(lam: float, s: float, t: float) -> float
```

```
exp_conditional_survival(0.5, 10, 2) -> 0.3678794
```

### Constraints
- \(0 \le n \le 100\), \(0 \le k \le 120\) (\(k \ge 1\) for the geometric), \(0 \le p \le 1\) (\(p > 0\) for the
  geometric).
- \(0 \le \lambda \le 50\) for the Poisson and \(\lambda > 0\) for the exponential; \(t \ge 0\) and
  \(0 \le s \le 10^6\). Simplify part (b) before you compute: for a large \(s\) both \(P(X > s + t)\) and
  \(P(X > s)\) underflow to zero in floating point.
- Answers are checked to a relative tolerance of \(10^{-9}\). Take \(0^0 = 1\), as Python does.

### What the interviewer is probing
- Can you build each formula from its story (count the sequences, take the limit) instead of reciting it?
- Do you know which convention you are using: trial of the first success or failures before it, rate or
  mean, survival or CDF?
- When is a Poisson a fair substitute for a binomial, and what does "memoryless" rule out?
