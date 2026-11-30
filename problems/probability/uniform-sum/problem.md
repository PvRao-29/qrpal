---
title: Adding Uniforms Until You Pass x
difficulty: Medium
order: 11
minutes: 25
tags: uniform, irwin-hall, integral equation, inclusion-exclusion
refs: MIT Quant Bible, §7.6; Zhou, ch. 4.5 (Sum of random variables)
---
You draw independent Uniform(0, 1) numbers one at a time and keep a running total. You stop at the first draw
that takes the total strictly above a target \(x\). Return the expected number of draws, for \(0 \le x \le 1\).

```
expected_draws(x: float) -> float
```

### Example
```
expected_draws(1.0) -> 2.71828...   # a constant you have met before
expected_draws(0.0) -> 1.0          # the first draw is already past 0
```

Hidden tests use other targets in \([0, 1]\), so you need the answer as a function of \(x\).

### Follow-up: the distribution of the sum
Return the probability that the sum of \(n\) independent Uniform(0, 1) draws is at most \(x\), for any
\(0 \le x \le n\).

```
prob_sum_below(n: int, x: float) -> float
```

```
prob_sum_below(2, 0.5) -> 0.125         # a corner triangle of the unit square
prob_sum_below(2, 1.5) -> 0.875
prob_sum_below(3, 1.0) -> 0.16666...    # 1/6
prob_sum_below(3, 2.0) -> 0.83333...    # 5/6
```

For \(x \le 1\) this is the quantity that drives the first part. For \(x > 1\) the faces of the unit cube start
to cut into the region, and you need one more idea.

### Constraints
- \(0 \le x \le 1\) for `expected_draws`; \(1 \le n \le 10\) and \(0 \le x \le n\) for `prob_sum_below`
- Answers are checked to a relative tolerance of \(10^{-9}\): use exact formulas, not simulation. (\(n\) is kept
  small so that evaluating the formula directly in floating point is accurate enough.)

### What the interviewer is probing
- Can you set up the expectation, either as \(\sum_n P(N > n)\) or as an integral equation in \(x\), and solve it?
- Do you know, or can you derive by induction, the volume \(x^n/n!\) of the corner simplex?
- Past \(x = 1\): do you reach for inclusion-exclusion (or convolution), and check yourself with the symmetry
  \(F(x) = 1 - F(n - x)\)?
