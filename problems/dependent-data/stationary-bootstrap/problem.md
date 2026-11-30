---
title: The Stationary Bootstrap
difficulty: Medium
order: 6
minutes: 25
tags: stationary bootstrap, block bootstrap, long-run variance, ar(1)
refs: Politis, D. N. and Romano, J. P. (1994), The stationary bootstrap, Journal of the American Statistical Association 89(428)
---
Fixed-length blocks make the resampled series non-stationary (the joins sit at fixed positions). The **stationary
bootstrap** makes the block lengths random instead. Put the series \(x_0, \dots, x_{n-1}\) on a circle and build the
resampled series \(X^*_0, \dots, X^*_{n-1}\) by an index chain:

- \(I_0\) is uniform on \(\{0, \dots, n-1\}\);
- for \(t \ge 1\): with probability \(p\) start a new block, \(I_t\) uniform on \(\{0, \dots, n-1\}\) (independent of the
  past); otherwise continue the block, \(I_t = (I_{t-1} + 1) \bmod n\);
- \(X^*_t = x_{I_t}\), and \(\bar x^* = \frac1n\sum_t X^*_t\).

Blocks therefore have geometric lengths with mean \(1/p\). Return the **exact** variance of \(\bar x^*\) over the
resampling (not a simulation).

```
sb_variance(xs: list, p: float) -> float
```

Return `None` for an empty list.

### Example
```
sb_variance([1, -1], 0.3)          -> 0.15           # the two values agree with probability p/2
sb_variance([1, 2, 3, 4, 5], 1.0)  -> 0.4            # p = 1: every value a fresh draw
sb_variance([1, 2, 3, 4], 0.5)     -> 0.21484375
```

Hint: first find \(E^*[\bar x^*]\), then \(\mathrm{Cov}^*(X^*_s, X^*_{s+j})\). What has to happen between \(s\) and
\(s + j\) for the two to be related at all?

### Follow-up: how long must the blocks be?
Suppose the data really are a stationary AR(1) with coefficient \(\phi\), \(\gamma_j = \gamma_0\phi^{|j|}\), and \(n\) is
large. Your answer above is then (up to end effects) a weighted sum of autocovariances. Its population version is
\(\sum_j (1-p)^{|j|}\gamma_j\), against the true long-run variance \(\sum_j \gamma_j\).

**(a)** Return the **capture ratio** \(\sum_{j=-\infty}^{\infty}(1-p)^{|j|}\gamma_j \big/ \sum_{j=-\infty}^{\infty}\gamma_j\).

**(b)** For \(0 < \phi < 1\), return the smallest mean block length \(1/p \ge 1\) whose capture ratio is at least
`ratio`. If single draws (\(p = 1\)) already achieve it, return `1.0`; if `ratio` \(\ge 1\), return `None` (only
infinitely long blocks capture everything).

```
sb_capture_ratio(phi: float, p: float) -> float
sb_mean_block_for(phi: float, ratio: float) -> float
```

```
sb_capture_ratio(0.5, 1.0)       -> 0.3333333333333333    # the i.i.d. bootstrap sees a third of it
sb_capture_ratio(0.5, 0.5)       -> 0.5555555555555556
sb_mean_block_for(0.5, 5 / 9)    -> 2.0
sb_mean_block_for(0.6, 0.8)      -> 7.875
```

### Constraints
- `sb_variance`: \(0 \le n \le 1000\), \(0 < p \le 1\), \(|x_t| \le 100\). A plain \(O(n^2)\) sum is fast enough; there
  is no need to simulate (and a simulation would not reach the tolerance).
- (a): \(-1 < \phi < 1\), \(0 < p \le 1\). (b): \(0 < \phi \le 0.999\), \(0 < \) `ratio`; one test asks for a ratio within
  \(10^{-6}\) of 1 at \(\phi = 0.999\), where the answer is about \(10^9\) and solving for \(1 - p\) first loses digits.
- Checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-15}\) near zero).

### What the interviewer is probing
- Can you reason about a resampling scheme as a Markov chain and get exact moments from it?
- Do you recognise the result as a kernel long-run variance estimator, with weights \((1-p)^j\)?
- Can you say how long the blocks must be for a persistent series, and why a too-short block makes the bootstrap
  standard error too small?
