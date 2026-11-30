---
title: Bold Play
difficulty: Hard
order: 11
minutes: 40
tags: gambler's ruin, first-step analysis, strategy
refs: Mosteller, problems 36-37 (Gambler's ruin; Bold play vs. cautious play); Zhou, ch. 5.1 (Gambler's ruin problem)
---
Every bet in this casino is at even odds: you may stake any amount up to your current fortune, and with
probability \(p\) you win the stake, otherwise you lose it. You need to reach a goal and nothing else matters:
you stop the moment you reach it, or when you are broke. The casino is unfavourable (\(p < 1/2\)), so every bet
loses money on average. The question is how to bet.

Measure money in units of the goal, so the goal is 1 and your fortune is \(x \in [0, 1]\). **Bold play** stakes
\(\min(x, 1 - x)\) every time: everything you have when \(x \le 1/2\), and exactly what you need to reach the goal
when \(x \ge 1/2\).

Return the probability that bold play reaches the goal, for a fortune of the form \(x = k / 2^m\):

```
bold_play_success(x: float, p: float) -> float
```

### Example
```
bold_play_success(0.5, 0.4)       -> 0.4         # one bet, all in
bold_play_success(0.75, 0.4)      -> 0.64        # stake 1/4: win (0.4), or fall to 1/2 and go all in: 0.4 + 0.6 * 0.4
bold_play_success(0.625, 0.4)     -> 0.496
bold_play_success(0.7109375, 0.5) -> 0.7109375   # a fair game
```

### Follow-up: any fortune, and the cautious alternative
Now your fortune is \(k\) units and the goal is \(n\) units (integers, \(0 \le k \le n\)), and bold play stakes
\(\min(k, n - k)\) units. The fraction \(k/n\) is usually not of the form \(k/2^m\), and then bold play can return
to a fortune it has held before: the game has no bound on its length, although it ends with probability 1.

```
bold_play_units(k: int, n: int, p: float) -> float        # success probability of bold play
timid_play_success(k: int, n: int, p: float) -> float     # success probability when every stake is one unit
bold_beats_timid(k: int, n: int, p: float) -> bool        # True when bold > (1 + 1e-9) * timid
```

```
bold_play_units(1, 3, 0.4)            -> 0.210526...   # 4/19
bold_play_units(20, 40, 18/38)        -> 0.473684...   # 9/19: one spin on red at roulette
timid_play_success(20, 40, 18/38)     -> 0.108...      # twenty dollars to forty, one dollar at a time
bold_beats_timid(20, 40, 18/38)       -> True
bold_beats_timid(1, 3, 0.4)           -> False         # with n = 3 every bold stake is one unit anyway
```

### Constraints
- `bold_play_success`: \(x = k/2^m\) with \(0 \le k \le 2^m\) and \(m \le 50\), passed as a float (such numbers
  are represented exactly); \(0 \le p \le 1\).
- `bold_play_units`: \(1 \le n \le 10^6\), \(0 \le k \le n\), \(0 \le p \le 1\). A system of \(n\) linear equations is far
  too slow at this size. Converting \(k/n\) to a float and reusing Part 1 is not exact either: a float keeps 53
  binary digits of \(k/n\), and the tests include small \(p\) and fortunes close to the goal, where the digits
  after that still matter.
- `timid_play_success` and `bold_beats_timid`: \(1 \le n \le 200\), \(0 \le k \le n\), \(0 < p < 1\). The tests of
  `bold_beats_timid` are never close to the \(10^{-9}\) margin except when the two probabilities are exactly equal.
- Answers are checked to a relative tolerance of \(10^{-9}\) (and \(10^{-12}\) absolute).

### What the interviewer is probing
- Do you condition on the first bet and get a functional equation, \(f(x) = p\,f(2x)\) below \(1/2\) and
  \(f(x) = p + q\,f(2x - 1)\) above, and see that it reads off the binary digits of \(x\)?
- When the digits never end, do you follow the sequence of fortunes, find the cycle, and close it with one linear
  equation instead of solving \(n\) of them?
- Can you explain why bold play beats timid play when \(p < 1/2\), and why that reverses when \(p > 1/2\)?
