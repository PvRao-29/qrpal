---
title: Race to the Target
difficulty: Easy
order: 4
minutes: 10
tags: backward induction, games
refs: Bester, Interview Primer, question 39 (the add-numbers game)
---
Two players share a running total that starts at 0. They take turns, and on each turn the player adds a whole
number from 1 to `max_step` to the total. The total may never go above `target`. Whoever makes the total
**exactly** `target` wins.

Both players play perfectly. Nothing is random, so one of them has a forced win. Work out who, and how.

```
first_player_wins(target: int, max_step: int) -> bool
winning_first_move(target: int, max_step: int) -> int
```

`winning_first_move` returns the number the first player should add on the very first turn in order to win
against any defence (it turns out to be unique), or `None` if the first player loses against best play.

### Example
```
first_player_wins(3, 3)       -> True     # just say 3
winning_first_move(3, 3)      -> 3
first_player_wins(4, 3)       -> False    # whatever you add, the opponent finishes
winning_first_move(4, 3)      -> None
winning_first_move(50, 10)    -> 6
```

### Follow-up: any set of steps
Now a move adds one of the numbers in the list `steps` (distinct positive integers, not necessarily \(1, 2,
\dots\)). The total still may never exceed `target`, and a player **with no legal move loses**. (Reaching
`target` exactly still wins, because the opponent then has nothing to add.)

Return every winning first move in increasing order, or an empty list if the first player loses.

```
winning_moves(target: int, steps: list) -> list
```

```
winning_moves(10, [1, 3, 4]) -> [1, 3]
winning_moves(7, [1, 3, 4])  -> []
winning_moves(4, [2, 3])     -> [3]       # after 3 the opponent is stuck; after 2 the opponent adds 2 and you are stuck
```

### Constraints
- Part 1: \(1 \le \text{target} \le 10^{15}\), \(1 \le \text{max\_step} \le 10^{9}\). Too large to tabulate: find
  the pattern.
- Follow-up: \(1 \le \text{target} \le 20000\); between 1 and 8 steps, each between 1 and 100. Small enough to
  tabulate, but do it with a loop: a recursion 20000 calls deep overflows Python's stack.
- Answers are compared exactly.

### What the interviewer is probing
- Do you start from the end and label positions as won or lost, instead of thinking forward from 0?
- Do you find the invariant that makes the winning strategy a one-line rule?
- When the neat pattern disappears (the follow-up), can you still solve it with the same labelling as a table?
