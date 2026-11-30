---
title: Who Blinks First
difficulty: Medium
order: 11
minutes: 25
tags: war of attrition, mixed strategies, backward induction
---
Two players fight over a prize worth \(V_1\) to player 1 and \(V_2\) to player 2. The fight runs in rounds
\(1, 2, 3, \dots\). At the start of each round both players decide, at the same time, whether to **quit** or **stay**:

- if exactly one player quits, the other wins the prize and the game ends;
- if both quit, nobody gets the prize and the game ends;
- if both stay, player \(i\) pays a cost \(c_i > 0\) and the game moves to the next round.

A player's payoff is the prize if they win, minus the total cost they paid. There is no discounting.

**Part 1: no deadline.** Find the **stationary** equilibrium in which player \(i\) quits with the same probability
\(q_i\) in every round (the game can go on forever). Return

```
attrition(V1: float, c1: float, V2: float, c2: float) -> dict
    # {"quit": [q1, q2], "win": [P(player 1 wins), P(player 2 wins)], "cost": expected total cost paid by both}
```

**Part 2: a deadline.** Now the players are symmetric (\(V\), \(c\)) and there are at most `rounds` rounds: if both
stay in the last round (and pay \(c\) for it), the game ends and they split the prize, \(V/2\) each. Find the
symmetric equilibrium (each player quits with probability \(q_t\) in round \(t\), the same for both) by working
backwards, and return

```
deadline_attrition(V: float, c: float, rounds: int) -> dict
    # {"quit": [q_1, ..., q_T], "value": a player's expected payoff, "cost": expected total cost paid by both}
```

### Example
```
attrition(10, 1, 10, 1)        -> {"quit": [0.0909, 0.0909], "win": [0.4762, 0.4762], "cost": 9.5238}
                                  # q = 1/11, P(win) = 10/21, cost = 200/21
deadline_attrition(10, 1, 3)   -> {"quit": [0, 0, 0], "value": 2, "cost": 6}
deadline_attrition(10, 1, 6)   -> {"quit": [0.0909, 0, 0, 0, 0, 0], "value": 0, "cost": 9.9174}
```
With three rounds left and a split worth 5 at the end, staying costs 3 in all and is always worth it.

### Constraints
- \(V_i > 0\), \(c_i > 0\), all at most 1000; \(1 \le\) `rounds` \(\le 2000\).
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Do you find each player's quitting rate from the **other** player's indifference, and notice the paradox: a
  player who values the prize more does not quit less often?
- Do you see that in the stationary equilibrium the expected costs eat the whole expected prize (full rent
  dissipation)?
- With a deadline, can you run backward induction with a mixed stage game, and explain why players stay put near
  the end and fight in earnest before it?
