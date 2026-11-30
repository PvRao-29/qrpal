---
title: The Poisoned Bottle
difficulty: Medium
order: 12
minutes: 15
tags: information, encoding, counting
refs: MIT Quant Bible, §7.7 (the poisoned wine question); Zhou, ch. 2.2 (Defective ball)
---
Exactly one of \(N\) bottles is poisoned. You have a group of testers and a fixed number of rounds.

- In each round, every tester who is still healthy may drink a sample from any set of bottles you choose (any
  number of bottles, and several testers may share a bottle).
- A tester who has drunk any poison shows it **by the end of that same round**, before the next round starts,
  and cannot be used again. Testers who drank no poison stay healthy and can be used in later rounds.
- You may choose who drinks what in a round after seeing the results of all earlier rounds.
- After the last round you must be able to name the poisoned bottle with certainty.

```
max_bottles(testers: int, rounds: int) -> int     # the largest N for which this is always possible
min_testers(bottles: int, rounds: int) -> int     # the fewest testers that can handle this many bottles
```

### Example
```
max_bottles(1, 1)     -> 2        # one tester tries one bottle; healthy means it was the other
max_bottles(10, 1)    -> 1024
max_bottles(0, 3)     -> 1        # with no testers you can only "find" the poison among one bottle
min_testers(1000, 1)  -> 10
min_testers(1, 4)     -> 0
min_testers(9, 2)     -> 2
min_testers(10, 2)    -> 3
```

### Follow-up: a balance scale
A different instrument, the same reasoning. You have `coins` coins that look identical. Exactly one is
counterfeit, and it is known to be **heavier** than the others. A two-pan balance tells you which pan is heavier,
or that they balance. Return the smallest number of weighings that is guaranteed to find the counterfeit.

```
min_weighings(coins: int) -> int
```

```
min_weighings(1) -> 0
min_weighings(3) -> 1      # weigh one against one
min_weighings(9) -> 2
min_weighings(10) -> 3
```

### Constraints
- \(0 \le \text{testers} \le 60\), \(1 \le \text{rounds} \le 20\), \(1 \le \text{bottles}, \text{coins} \le 10^{30}\).
- Answers are exact integers. Inputs can sit right next to an exact power, where floating-point logarithms round
  the wrong way.

### What the interviewer is probing
- Do you bound the answer by counting distinguishable outcomes before trying to design a scheme?
- Can you then build a scheme that reaches the bound (a labelling of the bottles)?
- Do you see that a second round changes the base, not the exponent?
