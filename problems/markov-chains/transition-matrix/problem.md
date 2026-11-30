---
title: Moving a Distribution
difficulty: Easy
order: 1
minutes: 10
tags: markov chain, transition matrix, matrix powers
refs: Conroy, A Collection of Dice Problems, Appendix D (Markov Chain Facts); Kolter & Do, Linear Algebra Review, §2.2 (Matrix-Vector Products); Zhou, ch. 5.1 (Markov chain)
---
`P` is the transition matrix of a Markov chain on states \(0, \dots, m-1\): `P[s][t]` is the probability of going
from `s` to `t` in one step, and every row sums to 1. A distribution over the states is a list `dist` of \(m\)
non-negative numbers summing to 1: `dist[s]` is the probability that the chain is in state `s` now.

Write two functions:

```
step(P: list, dist: list) -> list            # the distribution one step later
n_step(P: list, i: int, j: int, n: int) -> float   # P(X_n = j | X_0 = i), the (i, j) entry of P^n
```

Condition on where the chain is now: to be in `t` after the step, it was in some `s` and then moved from `s` to
`t`.

### Example
A two-state weather chain: state 0 is sunny, state 1 is rainy.

```
P = [[0.9, 0.1],
     [0.5, 0.5]]

step(P, [1.0, 0.0])   -> [0.9, 0.1]
step(P, [0.9, 0.1])   -> [0.86, 0.14]     # 0.9 * 0.9 + 0.1 * 0.5 = 0.86
n_step(P, 0, 1, 2)    -> 0.14             # sunny today, rainy in two days
n_step(P, 1, 0, 3)    -> 0.78
n_step(P, 1, 1, 0)    -> 1.0              # zero steps: you are where you started
```

### Follow-up: two states, any horizon
Take the general two-state chain that leaves state 0 with probability \(a\) and leaves state 1 with probability
\(b\):

$$P = \begin{pmatrix} 1 - a & a \\ b & 1 - b \end{pmatrix}.$$

Return the whole matrix \(P^n\) as a list of two rows, for \(n\) as large as \(10^9\). Multiplying by \(P\) a
billion times would take many minutes, so derive \(P^n\) in closed form. (A start: write
\(x_n = P(X_n = 0)\), express \(x_{n+1}\) through \(x_n\), and look at how far \(x_n\) is from its long-run value.)
The number \(1 - a - b\) will appear raised to the power \(n\).

```
two_state_n_step(a: float, b: float, n: int) -> list    # [[P^n[0][0], P^n[0][1]], [P^n[1][0], P^n[1][1]]]
```

```
two_state_n_step(0.1, 0.5, 2)       -> [[0.86, 0.14], [0.7, 0.3]]     # the weather chain again
two_state_n_step(0.3, 0.2, 10**9)   -> [[0.4, 0.6], [0.4, 0.6]]       # long run: every row is (b, a) / (a + b)
two_state_n_step(1.0, 1.0, 7)       -> [[0.0, 1.0], [1.0, 0.0]]       # flips every step
```

Edge cases your formula must handle:
- \(a + b = 0\): nothing ever moves and \(P^n\) is the identity. The usual formula divides by \(a + b\).
- \(a + b = 2\) (so \(a = b = 1\)): \(1 - a - b = -1\), nothing decays, and \(P^n\) alternates between the identity
  (even \(n\)) and the swap (odd \(n\)).
- Otherwise \(|1 - a - b| < 1\) and the part of \(P^n\) that remembers the start dies out geometrically. When
  \(a + b\) is tiny, such as \(10^{-9}\), it is still far from dead at \(n = 10^9\), so do not replace \(P^n\) by
  its limit just because \(n\) is large.
- \(n = 0\) gives the identity.

### Constraints
- Part 1: \(1 \le m \le 12\), \(0 \le n \le 500\), and \(0 \le i, j < m\). Entries of `P` and `dist` are floats;
  sums are 1 up to rounding. Answers are checked to a relative tolerance of \(10^{-9}\) (and \(10^{-12}\)
  absolute, for zeros).
- Follow-up: \(0 \le a, b \le 1\) and \(0 \le n \le 10^9\). Entries are checked to \(10^{-6}\) (relative or
  absolute), because raising a number like \(1 - 10^{-9}\) to the power \(10^9\) in floating point keeps only
  about seven digits.

### What the interviewer is probing
- Do you know that distributions are row vectors multiplied on the right, \(\mu_{n+1} = \mu_n P\), and not \(P\mu\)?
- For one entry of \(P^n\), do you push one start vector forward (\(m^2\) work per step) instead of multiplying
  whole matrices (\(m^3\) per step)?
- Can you split the two-state chain into its long-run part and a transient that shrinks by \(1 - a - b\) per
  step, and treat the degenerate cases \(a + b \in \{0, 2\}\) on purpose?
