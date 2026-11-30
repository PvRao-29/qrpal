---
title: Mixing Time
difficulty: Hard
order: 12
minutes: 45
tags: stationary distribution, mixing, markov chain, eigenvalues
refs: Kolter & Do, Linear Algebra Review, §3.12 (Eigenvalues and Eigenvectors) and §3.13 (Eigenvalues and Eigenvectors of Symmetric Matrices); Conroy, A Collection of Dice Problems, Appendix D (Markov Chain Facts)
---
An irreducible, aperiodic chain forgets where it started: the distribution of \(X_n\) tends to the stationary
distribution \(\pi\) whatever \(X_0\) was. Before you trust long-run averages from a simulated chain, or treat the
current state of a regime model as no longer informative, you want to know how long that takes. The standard
yardstick is the total variation distance from \(\pi\) after \(n\) steps from `start`:

$$d(n) = \tfrac12 \sum_j \big|(P^n)_{\text{start},\,j} - \pi_j\big| = \max_{A} \big|P(X_n \in A) - \pi(A)\big| .$$

It lies between 0 and 1, and it never increases with \(n\) (you may use this). The **mixing time** for a
tolerance \(\varepsilon\) is the smallest \(n \ge 0\) with \(d(n) \le \varepsilon\).

```
tv_distance(P: list, start: int, n: int) -> float      # d(n)
mixing_time(P: list, start: int, eps: float) -> int    # smallest n >= 0 with d(n) <= eps
```

`P[s][t]` is the probability of a step from `s` to `t`, for states \(0, \dots, m-1\), as in the other problems of
this topic.

### Example
```
P = [[0.9, 0.1],
     [0.2, 0.8]]                  # pi = (2/3, 1/3)

tv_distance(P, 0, 0)    -> 0.3333...     # 1 - pi_0
tv_distance(P, 0, 3)    -> 0.114333...   # 0.7^3 / 3
mixing_time(P, 0, 0.01) -> 10
mixing_time(P, 0, 0.5)  -> 0             # already within 0.5 at the start

lazy6 = lazy walk on a cycle of 6 states (stay with probability 1/2, else step to either neighbour)
tv_distance(lazy6, 0, 5)    -> 0.158203125   # 81/512
mixing_time(lazy6, 0, 0.25) -> 4

clusters = two groups of 5 states joined by one weak link (described below), bridge weight 1e-4
mixing_time(clusters, 0, 0.25) -> 86648
```

The test chains include lazy walks on cycles and on random graphs, a cycle with a drift (not reversible), and
pairs of clusters. In a pair of clusters with \(c\) states per group, every two states of the same group (and
every state with itself) are joined by an edge of weight 1, one bridge of weight \(\delta\) joins state \(c - 1\) to
state \(c\), and each step follows an edge out of the current state with probability proportional to its weight.
A chain that starts in one group cannot mix before it crosses the bridge, and it crosses very rarely.

### Follow-up: the spectral gap
For a reversible chain all eigenvalues of \(P\) are real, \(1 = \lambda_1 > \lambda_2 \ge \dots \ge \lambda_m \ge -1\).
The **absolute spectral gap** \(\gamma^* = 1 - \max(|\lambda_2|, |\lambda_m|)\) sets the speed: \(d(n)\) shrinks roughly
like \((1 - \gamma^*)^n\). Return \(\gamma^*\) for a reversible chain with 2 or 3 states.

```
spectral_gap(P: list) -> float
```

```
spectral_gap([[0.9, 0.1], [0.2, 0.8]])                            -> 0.3    # lambda_2 = 0.7
spectral_gap([[0.1, 0.9], [0.8, 0.2]])                            -> 0.3    # lambda_2 = -0.7: it oscillates as it converges
spectral_gap([[0.5, 0.25, 0.25], [0.25, 0.5, 0.25], [0.25, 0.25, 0.5]]) -> 0.75
spectral_gap([[0, 1, 0], [0.5, 0, 0.5], [0, 1, 0]])               -> 0.0    # periodic: it never mixes
```
You do not need an eigenvalue routine. Ask what you already know about the eigenvalues of \(P\) without computing
them: one of them, their sum, and their product.

### Constraints
- `tv_distance` and `mixing_time`: \(1 \le m \le 20\); \(P\) is irreducible and aperiodic; rows sum to 1 up to
  rounding. \(0 \le n \le 10^7\) and \(10^{-6} \le \varepsilon < 1\).
- Mixing times in the tests go above \(10^6\). Stepping a distribution through a 12-state chain a million times
  takes tens of seconds in Python, so find a way that needs far fewer products than
  the mixing time itself.
- No test puts \(d(n)\) within a relative \(10^{-7}\) of \(\varepsilon\) at the answer or at the step before it.
- `spectral_gap`: \(m \in \{2, 3\}\), \(P\) irreducible and reversible, possibly periodic (then \(\gamma^* = 0\)).
- Tolerances: `tv_distance` \(10^{-6}\) relative (\(10^{-12}\) absolute); `mixing_time` exact; `spectral_gap`
  \(10^{-7}\) relative (\(10^{-9}\) absolute).

### What the interviewer is probing
- Do you get \(\pi\) from a linear solve, not from running the chain, and can you say why total variation is the
  natural distance (the worst error in the probability of any event)?
- Do you use monotonicity: \(O(\log t)\) squarings of \(P\) and a binary search over \(n\), instead of \(t\) steps?
- Can you read \(\lambda_2\) of a small chain off its trace and determinant, and explain why one weak link makes
  the mixing time enormous?
