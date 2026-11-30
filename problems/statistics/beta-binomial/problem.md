---
title: Updating a Coin's Bias
difficulty: Medium
order: 13
minutes: 25
tags: bayesian, beta distribution, posterior, prediction
refs: MIT Quant Bible, §2.1 (Conditional Probability and Bayes' Theorem); Zhou, ch. 4.3 (Conditional probability and Bayes' formula: Unfair coin)
---
A coin lands heads with an unknown probability \(p\). Before seeing any flips your belief about \(p\) is a
Beta\((a, b)\) distribution, with density proportional to \(p^{a-1}(1-p)^{b-1}\) on \([0, 1]\); Beta\((1, 1)\)
is the uniform distribution. You then watch \(n\) flips and count \(k\) heads.

Return the mean of your updated (posterior) belief about \(p\). This is also the probability you should now
give to the next flip landing heads.

```
posterior_mean(a: float, b: float, k: int, n: int) -> float
```

### Example
```
posterior_mean(1, 1, 3, 3)   -> 0.8          # uniform prior, three heads out of three
posterior_mean(2, 2, 7, 10)  -> 0.6428571    # 9 / 14
posterior_mean(10, 10, 3, 3) -> 0.5652174    # a confident prior barely moves
```

### Follow-up: predictions and tail mass
**(a)** After the same data, return the probability that the **next \(m\) flips are all heads**. Average over
your remaining uncertainty about \(p\); do not plug in a single estimate.

```
prob_next_all_heads(a: float, b: float, k: int, n: int, m: int) -> float
```

```
prob_next_all_heads(1, 1, 0, 0, 4) -> 0.2
prob_next_all_heads(1, 1, 3, 3, 2) -> 0.6666667     # not 0.8 * 0.8
```

**(b)** Return the posterior probability that \(p > x\). For this part \(a\) and \(b\) are positive
**integers**, which makes an exact finite sum possible.

```
credible_mass_above(a: int, b: int, k: int, n: int, x: float) -> float
```

```
credible_mass_above(1, 1, 0, 0, 0.3) -> 0.7
credible_mass_above(1, 1, 3, 3, 0.5) -> 0.9375
```

### Constraints
- \(a, b > 0\) (positive integers, at most 3000, in part (b)), \(0 \le k \le n \le 500\), \(0 \le m \le 500\),
  \(0 \le x \le 1\). A strong prior makes \(a + b + n\) run into the thousands, where a binomial coefficient on
  its own no longer fits in a double although every probability does.
- Answers are checked to a relative tolerance of \(10^{-9}\): use exact formulas, not numerical integration.
  `math.lgamma` is available if you want Gamma or Beta functions of non-integer arguments.

### What the interviewer is probing
- Do you recognise the conjugate update, and can you read the prior as flips you have "already seen"?
- Do you see why the flips are not independent once \(p\) is uncertain, so that the chance of \(m\) heads in a
  row is not the \(m\)-th power of anything?
- Can you connect a Beta tail probability to a binomial one?
