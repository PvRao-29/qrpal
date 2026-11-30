---
title: Brownian Exit
difficulty: Medium
order: 9
minutes: 25
tags: brownian motion, stopping time, martingale, reflection principle
refs: Zhou, ch. 5.4 (Brownian motion; Stopping time/first passage time)
---
A price-like process moves as a Brownian motion with drift,

$$X_t = \mu t + \sigma W_t, \qquad X_0 = 0,$$

where \(W\) is a standard Brownian motion. There is a barrier at \(+a\) above and one at \(-b\) below
(\(a, b > 0\)). Let \(T\) be the first time \(X\) touches either barrier. This is gambler's ruin with the step
size taken to zero.

Derive the probability that the upper barrier is the one that gets hit, and the expected time until a barrier is
hit.

```
prob_hit_upper(a: float, b: float, mu: float, sigma: float) -> float       # P(X_T = +a)
expected_exit_time(a: float, b: float, mu: float, sigma: float) -> float   # E[T]
```

### Example
```
prob_hit_upper(1, 3, 0, 2)       -> 0.75          # no drift
expected_exit_time(1, 3, 0, 2)   -> 0.75
prob_hit_upper(1, 1, 0.5, 1)     -> 0.731058...   # drift towards the upper barrier
expected_exit_time(1, 1, 0.5, 1) -> 0.924234...
```

### Follow-up: the running maximum
Now there is no drift and no lower barrier. Return the probability that \(\sigma W\) reaches the level
\(a > 0\) at some time in \([0, t]\):

```
prob_max_exceeds(a: float, t: float, sigma: float) -> float    # P( max over 0 <= s <= t of sigma * W_s  >=  a )
```

```
prob_max_exceeds(1, 1, 1) -> 0.317310...
prob_max_exceeds(2, 1, 1) -> 0.045500...
```

### Constraints
- \(a, b, \sigma, t > 0\); \(\mu\) can have either sign.
- \(\mu\) can be exactly 0, and it can be tiny: down to \(10^{-14}\) in the tests, with \(a\), \(b\), \(\sigma\) of
  ordinary size. The formulas for \(\mu \ne 0\) turn into \(0/0\) there. The exit probability then needs
  \(e^x - 1\) for very small \(x\) (`math.expm1`), and the exit time has to go over to its driftless value
  instead of dividing rounding noise by \(\mu\).
- \(|2\mu(a + b)/\sigma^2| \le 500\) in every test, so no exponential you need overflows.
- Answers are checked to a relative tolerance of \(10^{-9}\). `math.erf` and `math.erfc` give the normal CDF.

### What the interviewer is probing
- Do you know which two martingales to stop (or which ODE with which boundary values to solve) for the exit
  side and for the exit time?
- Can you recover the driftless answers \(b/(a+b)\) and \(ab/\sigma^2\) as limits of your formulas, and say what
  breaks numerically on the way there?
- For the maximum: the reflection argument, the factor of two, and the fact that only \(a/(\sigma\sqrt t)\)
  matters.
