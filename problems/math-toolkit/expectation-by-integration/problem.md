---
title: Expectation by Integration
difficulty: Medium
order: 9
minutes: 20
tags: integration, expectation
refs: Zhou, ch. 3.2 (Expected value using integration)
---
The expected value of a function of a continuous random variable is an integral:
\(E[g(X)] = \int g(x)\,f(x)\,dx\), where \(f\) is the density of \(X\). The work is in splitting the integral at
the points where \(g\) changes its formula. Do three of these by hand and return the general answers.

\(U\) is uniform on \((0, 1)\). \(X\) is exponential with rate \(\lambda\): density \(\lambda e^{-\lambda x}\) for
\(x \ge 0\), mean \(1/\lambda\).

```
uniform_expected_max(c: float) -> float         # E[max(U, c)], for any real c
uniform_expected_abs(c: float) -> float         # E|U - c|, for any real c
exp_expected_min(lam: float, t: float) -> float # E[min(X, t)], for t >= 0
```

`c` can be any real number, including values outside \((0, 1)\). Your formula must be right there too.

### Example
```
uniform_expected_max(0.5)    -> 0.625
uniform_expected_max(-1.0)   -> 0.5          # the floor never binds
uniform_expected_max(2.0)    -> 2.0          # the floor always binds
uniform_expected_abs(0.5)    -> 0.25
uniform_expected_abs(0.0)    -> 0.5
exp_expected_min(1.0, 1.0)   -> 0.6321205588...
exp_expected_min(2.0, 0.0)   -> 0.0
```

### Follow-up: the tail formula
For a random variable \(X \ge 0\), the survival function is \(S(x) = P(X > x)\). You are given a survival function
that is a staircase:

- `times` \(= [t_0, t_1, \dots, t_m]\) with \(t_0 = 0 < t_1 < \dots < t_m\),
- `survival` \(= [s_0, s_1, \dots, s_m]\) with \(1 \ge s_0 \ge s_1 \ge \dots \ge s_m = 0\),

meaning \(S(x) = s_i\) for \(t_i \le x < t_{i+1}\), and \(S(x) = 0\) for \(x \ge t_m\). Return \(E[X]\).

```
expected_from_survival(times: list, survival: list) -> float
```

```
expected_from_survival([0, 1, 2, 3], [1, 2/3, 1/3, 0])  -> 2.0     # a fair three-sided die
expected_from_survival([0, 10], [0.25, 0])              -> 2.5     # 0 with probability 3/4, else 10
```

### Constraints
- \(|c| \le 100\); \(0.01 \le \lambda \le 100\), \(0 \le t \le 1000\), and \(\lambda t \ge 0.01\) unless \(t = 0\).
- Follow-up: \(1 \le m \le 1000\).
- Answers are checked to a relative tolerance of \(10^{-9}\): closed forms, not numerical integration.

### What the interviewer is probing
- Do you split the integral where the function changes form, and handle the cases where it never does?
- Can you check an answer against the obvious limits (\(c\) far below, far above, \(t \to 0\), \(t \to \infty\))?
- Do you know that \(E[X] = \int_0^\infty P(X > x)\,dx\) and when it saves work?
