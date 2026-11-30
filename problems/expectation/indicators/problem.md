---
title: Noodle Loops
difficulty: Easy
order: 1
minutes: 10
tags: linearity of expectation, indicators
refs: Zhou, ch. 4.5 (Connecting noodles); MIT Quant Bible, §2.2
---
A bowl holds \(n\) noodles, so \(2n\) loose ends stick out. You pick two loose ends uniformly at random from
all the loose ends in the bowl and tie them together. They may be the two ends of the same strand (which closes
a loop) or ends of two different strands (which makes one longer strand). You repeat this until no loose ends
are left, so everything in the bowl is a closed loop.

What is the expected number of loops?

```
expected_loops(n: int) -> float
```

### Example
```
expected_loops(1) -> 1.0             # the only two ends get tied
expected_loops(2) -> 1.3333333333    # 4/3
```
With two noodles there are 4 ends and 6 equally likely pairs for the first tie. Two of those pairs are the two
ends of one noodle; then you finish with 2 loops. Otherwise the noodles merge into one strand and you finish
with 1 loop. So the answer is \(2 \cdot \tfrac13 + 1 \cdot \tfrac23 = \tfrac43\).

### Follow-up: mixed neighbours
\(b\) boys and \(g\) girls stand in a single line, in a uniformly random order. Count the adjacent pairs
(positions \(i\) and \(i+1\)) made of one boy and one girl. Return the expected count.

```
expected_mixed_adjacent(b: int, g: int) -> float
```

```
expected_mixed_adjacent(1, 1)   -> 1.0
expected_mixed_adjacent(10, 10) -> 10.0
expected_mixed_adjacent(3, 0)   -> 0.0
```
A line of fewer than two people has no adjacent pairs, so the answer is 0.0.

### Constraints
- \(1 \le n \le 10^5\); \(0 \le b, g \le 10^6\)
- Answers are checked to a relative tolerance of \(10^{-9}\): return the exact expectation, not a simulation.

### What the interviewer is probing
- Do you reach for indicator variables and linearity instead of trying to find the distribution of the count?
- Do you notice that linearity needs no independence? The indicators here are clearly dependent.
- Can you say how the answer grows (the loops count grows like \(\tfrac12 \ln n\), which is tiny)?
