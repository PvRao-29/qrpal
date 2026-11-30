---
title: Summing Without Losing Pennies
difficulty: Easy
order: 4
minutes: 15
tags: floating point, summation, rounding error
---
Add 0.1 to itself 32,768 times in a loop and you are off by about \(6 \times 10^{-13}\) relative. Every addition
rounds the running total to 16 significant digits, and when the total is large the low digits of each new term
are simply discarded. Over a long P&L series, a portfolio of many small positions or a big likelihood, these
errors add up. Two cheap cures exist: carry the lost low part along (**compensated** summation), or add in a
balanced tree so that no partial sum is much larger than what is added to it (**pairwise** summation).

Do **not** use `math.fsum`, `fractions` or `decimal` in the first three functions.

**Kahan.** Keep a running sum `s` and a compensation `c`, both starting at 0. For each `x`: `y = x - c`,
`t = s + y`, `c = (t - s) - y`, `s = t`. Return `s`.

**Neumaier** (follow-up). Kahan assumes the running sum is larger than each new term. Neumaier's variant drops
that assumption: for each `x`, `t = s + x`; if `|s| >= |x|` add `(s - t) + x` to `c`, otherwise add `(x - t) + s`;
then `s = t`. Return `s + c`.

**Pairwise.** For a list of length 0 return 0.0, for length 1 its element; otherwise split at `n // 2` and return
the pairwise sum of the left half plus that of the right half.

```
kahan_sum(xs: list) -> float
pairwise_sum(xs: list) -> float
neumaier_sum(xs: list) -> float           # follow-up
```

### Example
```
sum([0.1] * 10)                         -> 0.9999999999999999
kahan_sum([0.1] * 10)                   -> 1.0
kahan_sum([1.0] + [1e-16] * 10000)      -> 1.000000000001        # the plain loop returns 1.0
pairwise_sum([1.0, 2.0, 3.0])           -> 6.0                   # 1.0 + (2.0 + 3.0)
kahan_sum([1.0, 1e100, 1.0, -1e100])    -> 0.0                   # the exact sum is 2
neumaier_sum([1.0, 1e100, 1.0, -1e100]) -> 2.0
```

### Follow-up: measuring the error
Return the errors of the plain left-to-right loop and of `kahan_sum`, each as (computed sum − exact sum), where the
exact sum is the true mathematical sum of the given doubles, and the difference is computed exactly and then
rounded to a double. Here you may use `fractions` or `math.fsum`.

```
summation_errors(xs: list) -> list        # [naive error, kahan error]
```

```
summation_errors([0.1] * 10)  -> [-1.6653345369377348e-16, -5.551115123125783e-17]
```

The exact sum of ten copies of the double `0.1` is \(1 + 5.55 \times 10^{-17}\), not 1, because the double `0.1`
is itself slightly above one tenth: the loop is low by one ulp of 1 plus that excess, and Kahan, which returns exactly 1.0, is low by the excess alone.

### Constraints
- Up to 40,000 terms, each of absolute value at most \(10^{300}\); partial sums never overflow.
- `kahan_sum` and `pairwise_sum` are only tested on sums whose terms mostly share a sign (\(\sum |x_i| \le
  3\,|\sum x_i|\)), and must be within a relative \(2 \times 10^{-15}\) of the exact sum: the plain loop fails most
  of these tests by a factor of 100 or more. `neumaier_sum` is also tested on heavy cancellation (as in the
  example) and is checked the same way.
- `summation_errors` is checked to a relative \(10^{-9}\) and no absolute tolerance, so an error of exactly 0 must
  be returned as 0.

### What the interviewer is probing
- Do you understand *why* the plain loop loses digits (the running total absorbs the low bits of small terms) and
  why its error grows with the number of terms?
- Can you explain what the compensation `c` holds, and why `(t - s) - y` recovers it exactly?
- Do you know the error bounds: \(O(n\,u)\) for the plain loop, \(O(u \log_2 n)\) pairwise, \(O(u)\) compensated,
  all times \(\sum |x_i|\)? And when compensated summation still fails?
