---
title: Racing to the Target at Pig
difficulty: Hard
order: 14
minutes: 50
timeout: 30
tags: dynamic programming, optimal stopping, games
refs: Conroy, A Collection of Dice Problems, problem 68 (the rules of Pig; that problem asks about a single turn)
---
Two players race to bank `target` points. They take turns, and player 1 moves first. On your turn you roll a fair
die with faces \(1, \dots, s\) as often as you like:

- a **1** ends your turn and you lose this turn's total (your banked score is safe);
- any other face \(r\) adds \(r\) to your turn total; if banked score plus turn total reaches `target`, you win at once;
- after any roll that did not end your turn you may **hold**: bank the turn total and pass the die.

You must roll at least once per turn (holding with a turn total of 0 is not allowed). Both players play to maximise
their own probability of winning.

```
win_probability(target: int, sides: int) -> float
state_win_probability(target: int, sides: int, me: int, opp: int, turn: int) -> float
```

`win_probability` is player 1's probability of winning from the start. `state_win_probability` is the winning
probability of the player about to decide (roll or hold) with banked score `me`, opponent's banked score `opp`, and
current turn total `turn` (with `me + turn < target`; `turn = 0` means the start of a turn, where you must roll).

### Example
```
win_probability(1, 6)                     -> 0.8571428571     # 6/7: any face but 1 wins
win_probability(5, 2)                     -> 0.5454545455
state_win_probability(1, 6, 0, 0, 0)      -> 0.8571428571
```
With `target = 1`, player 1 wins on the first roll with probability \(5/6\); otherwise the position repeats with the
roles swapped, so \(p = \tfrac56 + \tfrac16(1 - p)\).

### Constraints
- \(1 \le\) `target` \(\le 100\), \(2 \le\) `sides` \(\le 8\); at most 30 for every test but one, which plays the
  standard game (target 100, six-sided die) and must finish within the time limit.
- Answers are checked to a relative tolerance of \(10^{-9}\). Value iteration converges here, but slowly near the
  hard cases: either iterate until the largest change is below \(10^{-13}\) (and think about whether that is enough),
  or remove the cycles that force iteration.

### What the interviewer is probing
- Can you define the state, write the Bellman equation with a max over roll and hold, and see that it is circular
  (a bust hands the same pair of scores to your opponent)?
- Do you find an order of computation that leaves only a small cycle (pairs of banked scores, by decreasing sum),
  and solve that cycle by iteration or by policy iteration?
- What does the optimal policy look like compared with "hold at 20", and how much is moving first worth?
