---
title: Just One More Look
difficulty: Hard
order: 13
minutes: 50
tags: optional stopping, group sequential, significance, numerical integration, random walk
---
You test \(H_0: \mu = 0\) on a stream of independent \(N(\mu, 1)\) observations, but you look more than once. At each
**look** \(k\), after \(n_k\) observations in total, you compute \(Z_k = S_k/\sqrt{n_k}\) (\(S_k\) the sum so far) and
stop and reject \(H_0\) if \(|Z_k| \ge c\). If you never reject by the last look, you accept.

Return the **Type I error** of this procedure: the probability, when \(\mu = 0\), of rejecting at some look. Compute it
by numerical integration or an exact recursion, not by simulation; it must be right to six significant digits.

Then return the **Pocock constant**: the single \(c\) that makes the Type I error exactly \(\alpha\) for \(K\) equally spaced
looks (\(n_k = k\), any common batch size gives the same answer).

```
peeking_type1(looks: list, c: float) -> float      # looks = [n_1, n_2, ...], cumulative and increasing
pocock_constant(K: int, alpha: float) -> float
```

### Example
```
peeking_type1([50], 1.959964)            -> 0.05
peeking_type1([1, 2], 1.959964)          -> 0.0831178      # two looks: not 5%
peeking_type1([1, 2, 3, 4, 5], 1.959964) -> 0.1416893
pocock_constant(2, 0.05)                 -> 2.1782721
```

### Follow-up: boundaries that change
**(a)** Return the Type I error when look \(k\) has its own threshold \(b_k\): reject at look \(k\) if \(|Z_k| \ge b_k\).

**(b)** Return the O'Brien-Fleming constant: the \(C\) for which the boundaries \(b_k = C\sqrt{K/k}\), \(k = 1, \dots, K\)
(equally spaced looks), give Type I error \(\alpha\).

```
crossing_probability(looks: list, bounds: list) -> float
obrien_fleming_constant(K: int, alpha: float) -> float
```

```
crossing_probability([10, 20], [40.0, 1.959964])  -> 0.05       # the first look can never reject
obrien_fleming_constant(4, 0.05)                  -> 2.0242955
```

### Constraints
- 1 to 20 looks; \(n_1 \ge 1\) and each increment \(n_{k+1} - n_k\) is at least \(n_k/20\). Thresholds are between 0 and
  4 (a threshold of 0 always rejects; a first-look threshold of 40 never does in practice). \(1 \le K \le 10\) and
  \(0.01 \le \alpha \le 0.1\) for the constants.
- Answers are checked to a relative tolerance of \(10^{-6}\). The smallest tested Type I error is about \(2 \times 10^{-4}\).

### What the interviewer is probing
- Do you see repeated testing as a single test with a path-dependent rejection region, and know roughly how much
  peeking inflates the error?
- Can you write the recursion for the density of a random walk that has not yet been absorbed, and evaluate it
  accurately?
- Do you know what group-sequential designs (Pocock, O'Brien-Fleming) do about it, and how they differ?
