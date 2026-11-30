---
title: The Most Powerful Test
difficulty: Medium
order: 8
minutes: 25
tags: neyman-pearson, likelihood ratio, hypothesis test, power, binomial
---
An observation \(X\) takes one of \(m\) values. Under the null hypothesis it has probabilities `p0`, under the
alternative `p1` (two lists of length \(m\), each summing to one). A **randomised test** rejects the null with
probability \(\varphi(x) \in [0, 1]\) when it sees \(x\). Its **size** is \(\sum_x \varphi(x)p_0(x)\) and its
**power** is \(\sum_x \varphi(x)p_1(x)\).

Return the largest power a test of size at most \(\alpha\) can have.

```
np_power(p0: list, p1: list, alpha: float) -> float
```

### Example
```
np_power([0.1, 0.4, 0.5], [0.4, 0.4, 0.2], 0.15)            -> 0.45
np_power([0.2, 0.3, 0.5], [0.2, 0.3, 0.5], 0.05)            -> 0.05     # nothing to tell apart
np_power([0.0, 0.5, 0.5], [0.3, 0.6, 0.1], 0.0)             -> 0.3      # the first outcome is impossible under the null
```

### Follow-up: counting successes
\(X \sim \text{Binomial}(n, p)\), with \(H_0: p = p_0\) against \(H_1: p = p_1\) where \(p_1 > p_0\). The most powerful
test of size **exactly** \(\alpha\) rejects when \(X > c\), rejects with probability \(\gamma \in [0, 1)\) when
\(X = c\), and accepts otherwise. Return \([c, \gamma, \text{power}]\).

```
binomial_mp_test(n: int, p0: float, p1: float, alpha: float) -> list    # [c, gamma, power]
```

```
binomial_mp_test(10, 0.5, 0.75, 0.05) -> [8, 0.8933333, 0.4955589]
binomial_mp_test(1, 0.5, 0.9, 0.1)    -> [1, 0.2, 0.18]
```

### Constraints
- \(1 \le m \le 40\), \(0 \le \alpha \le 1\). Null probabilities can be as small as \(10^{-300}\) and can be 0.
- Follow-up: \(1 \le n \le 2000\), \(0 < p_0 < p_1 < 1\), \(10^{-50} \le \alpha < 1\). No test has \(\alpha\) within
  \(10^{-9}\) (relative) of a tail probability \(P_0(X > j)\), so \(c\) is unambiguous.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-15}\) near zero).

### What the interviewer is probing
- Can you state and prove the Neyman-Pearson lemma, and see it as "spend the size where the likelihood ratio is
  highest"?
- Do you know why randomisation is needed to hit the size exactly on a discrete space, and what it buys?
- Can you show the binomial test is uniformly most powerful, and compute far-tail binomial probabilities without
  losing them to cancellation?
