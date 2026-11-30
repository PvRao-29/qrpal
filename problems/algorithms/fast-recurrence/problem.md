---
title: Fast Recurrence
difficulty: Medium
order: 11
minutes: 25
tags: divide and conquer, matrix powers, numerical stability
refs: Zhou, ch. 5.1 (Markov chain); Kolter & Do, Linear Algebra Review, §3.12 (Eigenvalues and Eigenvectors)
---
A two-lag linear rule

$$a_n = c_1\, a_{n-1} + c_2\, a_{n-2}$$

is the skeleton of an AR(2) impulse response, of compounding with a lag, and of Fibonacci's rabbits. Stepping it
forward costs \(O(n)\). You need term number \(10^{18}\).

```
linear_recurrence(c1: int, c2: int, a0: int, a1: int, n: int, mod: int) -> int
```

Return \(a_n \bmod \text{mod}\), given the coefficients, the first two terms \(a_0, a_1\) and the index \(n\). All
inputs are integers; coefficients and starting values may be negative. The result must lie in
\(0, \dots, \text{mod} - 1\) (Python's `%` already behaves this way). Use \(O(\log n)\) arithmetic operations.

### Example
```
linear_recurrence(1, 1, 0, 1, 10, 1000)               -> 55           # Fibonacci: 0 1 1 2 3 5 8 13 21 34 55
linear_recurrence(1, 1, 0, 1, 10**18, 10**9 + 7)      -> 209783453
linear_recurrence(2, -1, 0, 1, 10**18, 10**9 + 7)     -> 49           # a_n = n, and 10^18 = 49 (mod 10^9 + 7)
linear_recurrence(5, 3, 7, 11, 0, 1000)               -> 7            # n = 0 is a0
```

### Follow-up: many steps of a Markov chain
`P` is the transition matrix of a small Markov chain: a list of rows, each row non-negative and summing to 1.
Return the \(n\)-step transition matrix \(P^n\) as a list of rows of floats, for \(n\) as large as \(10^9\).
\(P^0\) is the identity.

```
markov_power(P: list, n: int) -> list
```

```
markov_power([[0.9, 0.1], [0.5, 0.5]], 2)       -> [[0.86, 0.14], [0.7, 0.3]]
markov_power([[0.9, 0.1], [0.5, 0.5]], 10**9)   -> [[0.8333333333, 0.1666666667], [0.8333333333, 0.1666666667]]
```

**The catch.** Answers are compared, entry by entry, with a 60-digit computation to a relative tolerance of
\(10^{-9}\). Plain repeated squaring in floating point is *not* that accurate at \(n = 10^9\): try it on the
second example and look at the row sums. Work out where the error comes from and why it grows with \(n\). The
repair costs one line, and it uses the one thing you know for certain about every power of a stochastic matrix.

### Constraints
- \(0 \le n \le 10^{18}\), \(1 \le \text{mod} \le 10^{30}\) (Python integers do not overflow),
  \(|c_1|, |c_2|, |a_0|, |a_1| \le 10^9\).
- Follow-up: 1 to 6 states, \(0 \le n \le 10^9\); entries of `P` are decimals with at most three places.
  Entries of the answer smaller than \(10^{-12}\) are accepted as zero.
- A loop of \(n\) steps cannot finish for either part.

### What the interviewer is probing
- Do you turn a recurrence with memory into a first-order one on a small state vector, so that \(n\) steps become
  a matrix power?
- Do you know exponentiation by squaring and why it takes about \(\log_2 n\) multiplications?
- For the chain: can you reason about how rounding error propagates through repeated squaring, and connect the
  fix to the eigenvalue 1 and the stationary distribution?
