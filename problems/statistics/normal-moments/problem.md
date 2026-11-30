---
title: Moments of a Normal
difficulty: Medium
order: 5
minutes: 25
tags: normal distribution, moments, bivariate normal, expectation
refs: Bester, Interview Primer, questions 2 and 6; Zhou, ch. 4.4 (Moments of normal distribution); MIT Quant Bible, §7.5
---
\(X\) is normal with mean \(\mu\) and standard deviation \(\sigma\). Return the raw moment \(E[X^n]\) for a
non-negative integer \(n\).

Do the fourth moment of a mean-zero normal by hand first, then find a rule that produces every \(n\) and
every \(\mu\).

```
normal_moment(mu: float, sigma: float, n: int) -> float
```

### Example
```
normal_moment(0, 1, 4) -> 3.0
normal_moment(0, 2, 4) -> 48.0
normal_moment(1, 2, 3) -> 13.0
normal_moment(0, 3, 5) -> 0.0
```

### Follow-up: absolute difference and maximum
\((X, Y)\) is bivariate normal: \(X\) has mean \(m_1\) and standard deviation \(s_1\), \(Y\) has mean \(m_2\)
and standard deviation \(s_2\), and their correlation is \(\rho\). Return \(E|X - Y|\) and
\(E[\max(X, Y)]\).

```
expected_abs_diff(m1: float, s1: float, m2: float, s2: float, rho: float) -> float
expected_max(m1: float, s1: float, m2: float, s2: float, rho: float) -> float
```

```
expected_abs_diff(0, 1, 0, 2, 0) -> 1.7841241     # sqrt(10 / pi)
expected_max(0, 1, 0, 1, 0)      -> 0.5641896     # 1 / sqrt(pi)
expected_max(1, 2, 4, 2, 1)      -> 4.0           # here X - Y is the constant -3
```

The standard normal CDF is available through `math.erf`: \(\Phi(x) = \tfrac12\big(1 + \operatorname{erf}(x/\sqrt2)\big)\).

### Constraints
- \(0 \le n \le 20\), \(\sigma \ge 0\), \(s_1, s_2 \ge 0\), \(-1 \le \rho \le 1\).
- When \(X - Y\) has zero variance it is a constant; handle that case without dividing by zero. Tests of
  that case use values for which the variance is exactly zero in floating point.
- Answers are checked to a relative tolerance of \(10^{-9}\), so use closed forms, not simulation or
  numerical integration.

### What the interviewer is probing
- Can you get \(E[X^4] = 3\sigma^4\) by integration by parts, and do you notice that the same step gives a
  recursion for every moment?
- Do you reduce a two-variable question to a one-variable one before integrating anything?
- Do you relate the maximum to the absolute difference instead of integrating over two regions, and can you
  say how both answers move with the correlation?
