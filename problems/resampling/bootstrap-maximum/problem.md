---
title: Where the Bootstrap Breaks: the Maximum
difficulty: Hard
order: 8
minutes: 40
tags: bootstrap, order statistics, coverage, numerical stability
---
Returns, fill sizes, latencies: sometimes the quantity you care about is an **extreme**, such as the largest
value the process can produce. The natural estimate is the sample maximum, and the natural error bar is a
bootstrap. This problem measures how badly that goes.

Throughout, a bootstrap resample is \(n\) draws with replacement from the \(n\) observations (equal values are
still different observations), and "the bootstrap distribution" is the exact law over all \(n^n\) equally likely
resamples, not a simulation.

**(1) The atom.** The sample maximum value appears \(c\) times among the \(n\) observations. Return the probability
that a resample's maximum equals the sample maximum.

```
atom_at_max(n: int, c: int) -> float
```

**(2) The bootstrap's error bar.** Return `[bias, se]` of the exact bootstrap distribution of the resample maximum
\(M^*\): `bias` \(= E^*[M^*] - \max(x)\) and `se` \(= \sqrt{E^*[(M^* - E^*M^*)^2]}\).

```
bootstrap_max_moments(xs: list) -> list
```

### Example
```
atom_at_max(10, 1)                         -> 0.6513216    # 1 - 0.9^10
atom_at_max(10 ** 15, 1)                   -> 0.6321206    # nearly 1 - 1/e
bootstrap_max_moments([1, 2, 3, 4, 10])    -> [-2.0544, 2.9573367]
```
In the last call the resample maximum is 10 with probability \(1 - 0.8^5 = 0.67232\), and 4 with probability
\(0.8^5 - 0.6^5 = 0.24992\).

### Follow-up: what it implies, and a repair
For a continuous distribution the sample maximum is below the true upper end with probability 1, and
\(n(\theta - \max)\) has a continuous limit law. The bootstrap version has an atom of size about 0.63 at zero, so
it cannot converge to that law.

**(a) m-out-of-n.** Resample only \(m\) points (still from all \(n\) observations; assume a unique maximum).
Return the largest \(m \ge 1\) for which the probability that the resample maximum equals the sample maximum is at
most `target`, or `None` if even \(m = 1\) exceeds it.

```
m_out_of_n_size(n: int, target: float) -> int
```

**(b) A "95%" interval.** The data are \(n\) independent draws from \(U(0, \theta)\) and you want an interval for
\(\theta\). Use the **basic** bootstrap interval built from the exact bootstrap distribution of \(M^*\),
\([\,2\max - Q(1 - \alpha/2),\ 2\max - Q(\alpha/2)\,]\), where \(Q(q)\) is the smallest observed value \(v\) with
\(P^*(M^* \le v) \ge q\). Return its **exact coverage**, the probability over the data that it contains \(\theta\), as
a function of \(n\) and \(\alpha\). (It has a short closed form; find it.)

```
basic_interval_coverage(n: int, alpha: float) -> float
```

```
m_out_of_n_size(100, 0.1)            -> 10
basic_interval_coverage(10, 0.05)    -> 0.875
basic_interval_coverage(2, 0.05)     -> 0.5
```

### Constraints
- `atom_at_max`: \(1 \le c \le n \le 10^{18}\). For large \(n\), \(1 - c/n\) is not exactly representable and
  `(1 - c/n) ** n` is badly wrong (at \(n = 10^{15}\) it is off in the fourth digit).
- `bootstrap_max_moments`: \(1 \le n \le 20000\), values may repeat.
- `m_out_of_n_size`: \(1 \le n \le 10^{12}\), \(0 <\) `target` \(< 1\); the real-valued bound on \(m\) is at least 0.01
  from a whole number.
- `basic_interval_coverage`: \(1 \le n \le 10^{12}\), \(10^{-6} \le \alpha \le 0.5\); no boundary
  \(P^*(M^* \le v) = \alpha/2\) is within \(10^{-9}\) (relative) of a tie.
- Floats are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)); `m_out_of_n_size` must be exact.

### What the interviewer is probing
- Can you compute the bootstrap law of an order statistic directly, and see the atom?
- Do you know *why* the bootstrap fails here (the maximum is not a smooth function of the empirical
  distribution, and the parameter is at the edge of the support) and that resampling fewer points repairs it?
- Can you turn the coverage of an interval built from order statistics into a statement about uniform
  spacings, and get a closed form?
- Can you compute \(1 - (1 - c/n)^n\) for \(n = 10^{15}\)?
