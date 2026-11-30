---
title: Stationary Distribution
difficulty: Medium
order: 4
minutes: 25
tags: markov chain, stationary distribution, return time, linear system
refs: Conroy, A Collection of Dice Problems, Appendix D (Markov Chain Facts)
---
`P` is the transition matrix of a Markov chain on states \(0, \dots, n-1\): `P[s][t]` is the probability of going
from `s` to `t` in one step, and every row sums to 1. The chain is **irreducible**: every state can be reached
from every other state.

Such a chain has exactly one stationary distribution: the row vector \(\pi\) with non-negative entries summing
to 1 that satisfies \(\pi P = \pi\). Return it as a list.

```
stationary(P: list) -> list
```

### Example
```
P = [[0.7, 0.3],
     [0.1, 0.9]]
stationary(P) -> [0.25, 0.75]

# random walk on the path 0 - 1 - 2 - 3 - 4 (from an end you must step inward, otherwise left/right with 1/2 each)
stationary(path) -> [0.125, 0.25, 0.25, 0.25, 0.125]
```

### Follow-up: two kinds of waiting time
Start the chain at `i`.

```
mean_return_time(P: list, i: int) -> float              # expected steps until it is at i again (at least one step)
mean_first_passage(P: list, i: int, j: int) -> float    # expected steps until it first stands on j, for j != i
```

```
mean_return_time(P, 0)      -> 4.0          # the 2-state chain above
mean_first_passage(P, 0, 1) -> 3.3333...    # 10/3
```

### Constraints
- \(1 \le n \le 64\). Entries are non-negative floats; rows sum to 1 up to rounding.
- The chain is irreducible but **not necessarily aperiodic**, and it may mix very slowly. The tests include
  periodic chains (walks on bipartite graphs, where \(P^k\) never settles) and chains whose off-diagonal
  probabilities are around \(10^{-6}\). Multiplying a start vector by `P` over and over fails on the first kind and
  needs millions of steps on the second, so solve the linear equations.
- `mean_first_passage` is only called with \(i \ne j\).
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- \(\pi P = \pi\) is \(n\) equations of rank \(n - 1\). Do you know which piece of information is missing and how to
  put it in?
- Do you know what \(\pi\) means when the chain is periodic (a long-run fraction of time, not a limit of \(P^k\))?
- Return time and first-passage time: one comes for free from \(\pi\), the other needs its own system. Do you
  keep them apart?
- For a random walk on a graph, can you write \(\pi\) down without solving anything?
