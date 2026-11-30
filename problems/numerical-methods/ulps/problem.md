---
title: Counting Doubles
difficulty: Easy
order: 3
minutes: 15
tags: floating point, machine epsilon, bit manipulation
---
A double is a sign bit, an 11-bit exponent and a 52-bit fraction. Between 1 and 2 there are exactly \(2^{52}\) of
them, evenly spaced \(2^{-52} \approx 2.2 \times 10^{-16}\) apart (machine epsilon); between 2 and 4 the spacing
doubles, and so on. The gap next to a number is its **ulp** (unit in the last place). "Are these two prices
equal?" and "how wrong is this result?" are both best answered by counting how many doubles lie between two
numbers.

Use `struct` to get at the bits (`struct.unpack('<q', struct.pack('<d', x))[0]` gives the 64-bit pattern as a
signed integer). Do **not** use `math.nextafter` or `math.ulp`.

```
next_up(x: float) -> float          # the smallest double strictly greater than x
ulp(x: float) -> float              # next_up(|x|) - |x|: the gap just above |x|
ulp_distance(a: float, b: float) -> int
```

`ulp_distance` is the number of steps of `next_up` it takes to get from the smaller of the two numbers to the
larger, except that `0.0` and `-0.0` count as the same number (distance 0).

### Example
```
next_up(1.0)                  -> 1.0000000000000002
next_up(1.5)                  -> 1.5000000000000002     # 1.5 * (1 + 2**-52) overshoots by one gap
next_up(-1.0)                 -> -0.9999999999999999    # below 1 the gaps are half as wide
next_up(0.0)                  -> 5e-324                 # the smallest subnormal
ulp(1.0)                      -> 2.220446049250313e-16
ulp(1e16)                     -> 2.0
ulp_distance(0.1 + 0.2, 0.3)  -> 1
ulp_distance(1.0, 2.0)        -> 4503599627370496       # 2**52
ulp_distance(-0.0, 0.0)       -> 0
```

### Follow-up: rounding up on purpose
Floating-point division rounds to the **nearest** double. For an upper bound (an interval-arithmetic margin, a
price you must not undercut) you want the smallest double that is \(\ge p/q\) exactly. Return it for integers
\(p\) and \(q\).

```
round_up_div(p: int, q: int) -> float
```

```
round_up_div(1, 3)    -> 0.33333333333333337     # 1/3 rounds down to 0.3333333333333333
round_up_div(2, 3)    -> 0.6666666666666667      # 2/3 already rounds up
round_up_div(1, 2)    -> 0.5                     # exact
round_up_div(-1, 3)   -> -0.3333333333333333     # rounding up a negative number moves it toward 0
```

Python's `Fraction(x)` is the exact value of a double `x`, and `p / q` on integers is correctly rounded.

### Constraints
- `next_up`: \(x\) is any finite double below the largest one (`1.7976931348623157e308`), including subnormals and
  \(-0.0\). `ulp`: any finite double whose `next_up` is finite. `ulp_distance`: any two finite doubles.
- `round_up_div`: \(|p|, |q| \le 10^{40}\), \(q \ne 0\), and \(10^{-310} \le |p/q| \le 10^{300}\) or \(p = 0\).
- Doubles must be returned **exactly** (a tolerance of zero). A zero may have either sign.

### What the interviewer is probing
- Do you know the layout of a double, and that the bit patterns of positive doubles are ordered like the numbers?
- Can you handle the cases that break a naive "add machine epsilon": a number that is not a power of two,
  negative numbers, zero, subnormals?
- Do you know that `x * (1 + eps)` and `x + eps` are not the next double, and that floating-point equality
  should be judged in ulps?
