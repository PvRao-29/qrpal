---
title: Taylor Polynomials
difficulty: Medium
order: 6
minutes: 20
tags: taylor series, approximation
refs: Zhou, ch. 3.4 (Taylor's series); Max Dama on Automated Trading, §6.5 (the series for log(1 + x) behind Kelly ≈ Markowitz)
---
A Taylor polynomial replaces a function by a polynomial that has the same value and the same first \(n\)
derivatives at one point. Near that point the two are almost indistinguishable, which is how quick estimates such
as \(e^{0.05} \approx 1.05\) are made, and how most library functions are computed.

**The exponential.** Return \(T_n(x)\), the degree-\(n\) Taylor polynomial of \(e^x\) about 0, evaluated at \(x\).
\(T_0(x) = 1\).

```
exp_taylor(x: float, n: int) -> float
```

**How many terms?** Return the smallest degree \(n \ge 0\) for which the polynomial is within `eps` of the truth:

$$\left|\,e^x - T_n(x)\,\right| < \text{eps}.$$

Measure the error against `math.exp(x)`, exactly as written (the actual error, not an upper bound on it).

```
terms_needed(x: float, eps: float) -> int
```

### Example
```
exp_taylor(1.0, 0)        -> 1.0
exp_taylor(1.0, 2)        -> 2.5
exp_taylor(1.0, 4)        -> 2.7083333333...      # e = 2.71828...
exp_taylor(-0.5, 3)       -> 0.6041666666...      # e^-0.5 = 0.60653...
terms_needed(1.0, 0.005)  -> 5                    # errors: 1.72, 0.72, 0.22, 0.052, 0.0099, 0.0016
terms_needed(0.1, 0.001)  -> 2
terms_needed(-5.0, 1.5)   -> 0                    # |e^-5 - 1| = 0.993 is already below 1.5 (degree 1 is worse: 4.0)
```

### Follow-up: the binomial series
Return the Taylor polynomial of \((1 + x)^a\) about \(x = 0\), up to and including the term in
\(x^{\text{order}}\). The exponent \(a\) is any real number: \(a = \tfrac12\) gives square roots, \(a = -1\)
reciprocals, \(a = 10\) a tenth power.

```
binomial_approx(a: float, x: float, order: int) -> float
```

```
binomial_approx(0.5, 0.02, 1)  -> 1.01          # sqrt(1.02) = 1.0099504938...
binomial_approx(0.5, 0.02, 2)  -> 1.00995
binomial_approx(10, -0.02, 2)  -> 0.818         # 0.98^10 = 0.8170728...
binomial_approx(-1, 0.05, 2)   -> 0.9525        # 1/1.05 = 0.952380...
```

### Constraints
- `exp_taylor`: \(|x| \le 10\), \(0 \le n \le 60\).
- `terms_needed`: \(|x| \le 6\), \(10^{-8} \le \text{eps} \le 2\). No test puts the error at the answer, or at the
  degree before it, within 5% of `eps`, so rounding cannot change the result.
- `binomial_approx`: \(|a| \le 20\), \(|x| \le 0.5\), \(0 \le \text{order} \le 4\).
- Float answers are checked to a relative tolerance of \(10^{-9}\); `terms_needed` must match exactly.

### What the interviewer is probing
- Can you produce the coefficients from derivatives instead of from memory?
- Do you build each term from the previous one, rather than recomputing powers and factorials?
- Do you have a feel for how fast the error falls, and for what happens when \(x\) is large or negative?
