---
title: Van der Corput and Halton
difficulty: Medium
order: 16
minutes: 20
tags: quasi-monte carlo, low discrepancy, monte carlo
---
Random points clump and leave gaps; that is why plain Monte Carlo's error falls only like \(1/\sqrt n\).
**Low-discrepancy** (quasi-random) sequences fill space evenly on purpose, and for smooth integrands in moderate
dimension they converge almost like \(1/n\). They are used in derivative pricing and risk, where every path is
expensive.

**Van der Corput.** Write \(n\) in base \(b\) and mirror its digits about the radix point: \(n = 6 = 110_2\) maps to
\(0.011_2 = 0.375\). This **radical inverse** \(\varphi_b(n)\) runs through \(0, \tfrac12, \tfrac14, \tfrac34,
\tfrac18, \dots\), always landing in the largest gap left so far.

**Halton.** Point \(i\) of the \(d\)-dimensional Halton sequence is \((\varphi_2(i), \varphi_3(i), \varphi_5(i),
\dots)\), one prime base per coordinate, starting from \(i = 1\).

**Star discrepancy** (one dimension) measures the worst unevenness over intervals \([0, t)\):

$$D^\*_N = \sup_{0 \le t \le 1} \left|\frac{\#\{i : x_i < t\}}{N} - t\right|.$$

```
van_der_corput(n: int, base: int) -> float
halton(n: int, dims: int) -> list                # n points, each a list of dims coordinates
star_discrepancy(xs: list) -> float
```

### Example
```
van_der_corput(6, 2)          -> 0.375
van_der_corput(5, 3)          -> 0.7777777777777778      # 12_3 -> 0.21_3 = 7/9
halton(3, 3)                  -> [[0.5, 0.333..., 0.2], [0.25, 0.666..., 0.4], [0.75, 0.111..., 0.6]]
star_discrepancy([0.25, 0.75])   -> 0.25
star_discrepancy([0.9])          -> 0.9                  # look just below the point, not only at it
```

### Follow-up: why Halton needs care in high dimension
The 15th and 16th Halton coordinates use bases 47 and 53. Return the Pearson correlation between coordinates `d1`
and `d2` (0-based) over the points with indices 1 to \(n\).

```
halton_correlation(n: int, d1: int, d2: int) -> float
```

```
halton_correlation(40, 14, 15)    -> 1.0          # the first 40 points of that pair lie on a line
```

### Constraints
- \(0 \le n \le 10^{15}\), \(2 \le b \le 100\). `halton`: up to 200 points, up to 20 dimensions. `star_discrepancy`:
  up to 1000 numbers in \([0, 1)\), ties allowed. `halton_correlation`: \(n \le 1000\), \(0 \le d_1 < d_2 < 20\).
- Coordinates and discrepancies are checked to a relative \(10^{-14}\); correlations to \(10^{-9}\).

### What the interviewer is probing
- Can you compute the radical inverse exactly, and explain why the sequence fills gaps instead of clumping?
- Can you turn a supremum over a continuum of \(t\) into a finite maximum, without missing the one-sided limits?
- Do you know the weaknesses: large bases correlate in the first points, and scrambling or leaping is used in
  practice (or Sobol' sequences instead)?
