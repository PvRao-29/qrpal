---
title: Waiting for a Pattern
difficulty: Hard
order: 10
minutes: 30
tags: pattern waiting time, martingale, markov chain
refs: Conroy, A Collection of Dice Problems, problems 2 and 3; Zhou, ch. 5.1 (Coin triplets) and ch. 5.2 (Coin sequence)
---
Symbols are drawn one at a time, independently, from a fixed distribution. `probs` maps each symbol (a
one-character string) to its probability. You are watching the stream for `pattern`, a string that has to show
up as a contiguous block.

How many draws do you expect to make until the pattern has appeared for the first time? Count every draw from
the very first one up to and including the draw that completes the pattern.

```
expected_wait(pattern: str, probs: dict) -> float
```

### Example
```
d6   = {"1": 1/6, "2": 1/6, "3": 1/6, "4": 1/6, "5": 1/6, "6": 1/6}
coin = {"H": 0.5, "T": 0.5}

expected_wait("65", d6)    -> 36.0
expected_wait("66", d6)    -> 42.0     # same length, same probability, longer wait
expected_wait("HTH", coin) -> 10.0
expected_wait("THH", coin) -> 8.0
expected_wait("H", {"H": 0.2, "T": 0.8}) -> 5.0
```

### Follow-up: which pattern shows up first?
Two patterns `a` and `b` are watched on the same stream. Return the probability that `a` is completed before
`b` is.

```
prob_first(a: str, b: str, probs: dict) -> float
```

```
prob_first("THH", "HHH", coin) -> 0.875
prob_first("65", "66", d6)     -> 0.5
```

Neither pattern occurs inside the other as a contiguous block. In particular they differ, neither is a suffix
of the other, and so the two can never be completed by the same draw. Their lengths may differ.

### Constraints
- `probs` has between 1 and 26 symbols; every probability is positive and they sum to 1 (up to float rounding,
  no need to renormalise). Every character of every pattern is a key of `probs`.
- \(1 \le\) pattern length \(\le 12\).
- The stream starts empty: nothing has been drawn before the first draw.
- Answers are checked to a relative tolerance of \(10^{-9}\). Solve it exactly (a closed form, or a linear
  system over the states of a matching automaton); a simulation will not get there. Expected waits in the tests
  stay below \(10^5\), so solving such a system in floating point is accurate enough.

### What the interviewer is probing
- Can you explain why 66 takes longer than 65 although both occur once per 36 rolls in the long run?
- Do you find the right state ("how much of the pattern is currently matched") and handle a mismatch that
  still leaves part of the pattern matched, instead of always falling back to zero?
- For the race: do you avoid comparing expected waits? HHH waits 14 flips and THH waits 8, yet the race is
  7 to 1, not 14 to 8.
