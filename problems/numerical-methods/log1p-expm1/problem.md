---
title: Small Returns, Lost Digits
difficulty: Easy
order: 1
minutes: 10
tags: floating point, cancellation, log returns
refs: Goldberg, What Every Computer Scientist Should Know About Floating-Point Arithmetic (1991), section "Cancellation", Theorem 4
---
A daily return of one basis point is \(r = 10^{-4}\); an intraday return can be \(10^{-9}\). Turning such a return
into a log return, \(\ln(1 + r)\), looks harmless. But a double near 1 has only about 16 significant digits *in
total*, so forming \(1 + r\) first throws away the low digits of \(r\) before the logarithm ever sees them.
`math.log(1 + 1e-10)` is wrong in the eighth significant digit, and `math.log(1 + 1e-17)` returns exactly 0.

Write the two functions that every numerics library provides for this, **without** calling `math.log1p` or
`math.expm1` (you may use `math.log` and `math.exp`):

```
log1p(x: float) -> float      # ln(1 + x), for x > -1
expm1(x: float) -> float      # e^x - 1
```

Both must have a **relative** error below \(10^{-12}\) for every input in range, including the tiny ones.

### Example
```
log1p(1e-10)     -> 9.9999999995e-11          # math.log(1 + 1e-10) gives 1.00000008269e-10
log1p(1e-17)     -> 1e-17                     # math.log(1 + 1e-17) gives 0.0
log1p(-0.5)      -> -0.6931471805599453
expm1(1e-10)     -> 1.00000000005e-10
expm1(0.0)       -> 0.0
expm1(-50.0)     -> -0.9999999999999999999998...  # prints as -1.0
```

### Follow-up: compounding a tiny rate
A rate \(r\) earned for \(n\) periods (not necessarily a whole number) grows 1 into \((1 + r)^n\). Return the
**total return** \((1 + r)^n - 1\), with relative error below \(10^{-12}\). Here you may use anything in `math`.

```
compound(r: float, n: float) -> float
```

```
compound(0.05, 2)        -> 0.1025
compound(1e-12, 252)     -> 2.52e-10 (to 12 digits)     # (1 + r) ** n - 1 gives 2.5201796...e-10
compound(-0.01, 0.5)     -> -0.005012562893380...
```

### Constraints
- `log1p`: \(-1 < x \le 10^{300}\). `expm1`: \(-700 \le x \le 700\). `compound`: \(-0.99 \le r \le 10\),
  \(0 \le n \le 10^4\), and \(|n \ln(1 + r)| \le 700\).
- Every answer is checked with a relative tolerance of \(10^{-12}\) and **no** absolute tolerance, so an answer of
  \(10^{-17}\) must be right in its own twelve leading digits. Zero must come back as exactly 0.
- The hidden tests include inputs from \(10^{-300}\) to \(10^{-5}\) in size, where the direct formulas fail.

### What the interviewer is probing
- Do you see that the damage is done by the rounding of \(1 + x\) (or by the subtraction \(e^x - 1\)), not by the
  logarithm or the exponential?
- Can you repair the result with a correction that uses the rounded value itself, instead of switching to a
  Taylor series with a cut-off you have to tune?
- Can you rewrite a compound return so the small quantity never meets 1 before it has to?
