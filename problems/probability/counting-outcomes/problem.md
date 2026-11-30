---
title: Counting, Complements and Unions
difficulty: Easy
order: 1
minutes: 10
tags: counting, complement, inclusion-exclusion
refs: MIT Quant Bible, §7.3; Conroy, A Collection of Dice Problems, problem 15; Zhou, ch. 4.1 (Basic Probability Definitions and Set Operations)
---
Three ground-floor skills: count equally likely outcomes, go through the complement, and add events without
counting anything twice.

**Counting.** Two fair dice, each with faces \(1, 2, \dots,\) `sides`, are rolled. Return the probability that
the two faces add up to `total`. If that total cannot happen, the probability is `0.0`.

**Complement.** Each of `n` independent trials succeeds with probability `p`. Return the probability that **at
least one** of them succeeds.

```
prob_sum(sides: int, total: int) -> float
prob_at_least_one(p: float, n: int) -> float
```

### Example
```
prob_sum(6, 7)             -> 0.16666...   # 6 of the 36 ordered outcomes
prob_sum(6, 4)             -> 0.08333...   # (1,3), (2,2), (3,1)
prob_sum(6, 13)            -> 0.0
prob_at_least_one(1/6, 4)  -> 0.51774...   # at least one six in four rolls: 671/1296
prob_at_least_one(0.5, 3)  -> 0.875
```

### Follow-up: unions, and what you can say without independence
For events \(A\), \(B\), \(C\) in one experiment:

```
prob_union(pa: float, pb: float, pab: float) -> float                    # P(A or B)
prob_union3(singles: list, pairs: list, triple: float) -> float          # P(A or B or C)
prob_neither_bounds(pa: float, pb: float) -> list                        # [lowest, highest] P(neither A nor B)
```

- `prob_union` is given \(P(A)\), \(P(B)\) and \(P(A \text{ and } B)\).
- `prob_union3` is given `singles` \(= [P(A), P(B), P(C)]\), `pairs`
  \(= [P(A \text{ and } B),\ P(A \text{ and } C),\ P(B \text{ and } C)]\) and `triple`
  \(= P(A \text{ and } B \text{ and } C)\).
- `prob_neither_bounds` is given only \(P(A)\) and \(P(B)\). Nothing is known about how the two events depend
  on each other. Return the smallest and the largest value that \(P(\text{neither } A \text{ nor } B)\) could
  have, as a two-element list.

```
prob_union(13/52, 4/52, 1/52)                                -> 0.30769...   # one card: a heart or a king, 16/52
prob_union3([15/30, 10/30, 6/30], [5/30, 3/30, 2/30], 1/30)  -> 0.73333...   # a number from 1..30 divisible by 2, 3 or 5
prob_neither_bounds(0.4, 0.7)                                -> [0.0, 0.3]
```

The last one is the weekend forecast: a 40% chance of rain on Saturday and 70% on Sunday. If the two days were
independent, the chance of a dry weekend would be \(0.6 \times 0.3 = 0.18\). Without that assumption all you
can say is that it lies somewhere between 0 and 0.3.

### Constraints
- \(1 \le\) `sides` \(\le 1000\); `total` is any integer. \(0 \le p \le 1\) and \(0 \le n \le 1000\) (some tests use a tiny \(p\), such as \(10^{-12}\): keep its digits); with
  \(n = 0\) there is nothing to succeed, so the answer is 0.
- The follow-up inputs are always consistent (they come from real events), and all probabilities are in \([0, 1]\).
- Answers are checked to a relative tolerance of \(10^{-9}\), with an absolute floor of \(10^{-12}\) for
  answers that are zero.

### What the interviewer is probing
- Do you count **ordered** outcomes, which are equally likely, rather than treating the possible totals as
  equally likely?
- Do you turn "at least one" into "one minus none" without being told?
- Do you notice when a question does not give you independence, and can you say what the answer could be at
  the two extremes?
