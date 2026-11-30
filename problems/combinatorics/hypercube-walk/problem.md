---
title: Walking the Hypercube
difficulty: Medium
order: 18
minutes: 25
tags: random walk, hitting time, symmetry
---
The vertices of the \(d\)-dimensional hypercube are the \(2^d\) binary strings of length \(d\); two are joined when they differ
in one coordinate. A walker flips one coordinate per step, chosen uniformly among the \(d\), independently of the past.
(It is a model of \(d\) independent on/off switches with one random switch toggled at a time, or of Ehrenfest's two
urns.)

```
hitting_time(d: int, s: int) -> float     # expected steps to reach a target vertex from one at distance s from it
escape_prob(d: int) -> float              # from a corner: P(reach the opposite corner before returning to the start)
```

The distance between two vertices is the number of coordinates in which they differ.

### Example
```
hitting_time(2, 2)   -> 4.0      # the square: opposite corner
hitting_time(3, 3)   -> 10.0     # the cube
hitting_time(3, 1)   -> 7.0      # a neighbour of the target is not much closer
escape_prob(2)       -> 0.5
escape_prob(3)       -> 0.4
```

### Follow-up: absorbing at both ends
Start from a string with \(w\) ones. Return the expected number of steps until the string is all zeros **or** all ones
(whichever comes first).

```
ehrenfest_absorb(d: int, w: int) -> float
```

```
ehrenfest_absorb(2, 1)   -> 1.0
ehrenfest_absorb(4, 2)   -> 8.0
```

### Constraints
- `hitting_time`: \(1 \le d \le 1000\), \(0 \le s \le d\). The answers grow like \(2^d\) (up to about \(10^{301}\)).
- `escape_prob`: \(1 \le d \le 10^5\).
- `ehrenfest_absorb`: \(1 \le d \le 1000\), \(0 \le w \le d\).
- Relative tolerance \(10^{-9}\) (absolute \(10^{-12}\) where the answer is 0). A linear system over \(2^d\) vertices is out of
  the question beyond \(d \approx 12\), and even the reduced \((d+1)\)-state system is a trap in floating point: the
  answers span 300 orders of magnitude, and plain elimination loses all relative accuracy. Prefer recursions and sums
  of positive terms.

### What the interviewer is probing
- Do you use the symmetry to collapse \(2^d\) states to \(d + 1\) distances, and get the transition probabilities right?
- Can you solve a birth-death chain by a one-dimensional recursion (time to step down one level) rather than a full
  linear solve, and keep it numerically stable?
- Do you know the gambler's-ruin formula for birth-death chains (or its electrical-network form) for escape
  probabilities?
