---
title: Splitting a Pie, One Offer at a Time
difficulty: Medium
order: 10
minutes: 20
tags: bargaining, subgame perfection, backward induction
---
Two players split a pie of size 1. In round 1, player 1 proposes a split \((x, 1 - x)\); player 2 accepts (the game
ends) or rejects. After a rejection the roles swap: in round 2 player 2 proposes and player 1 responds, and so on,
alternating. A share \(s\) received in round \(t\) is worth \(\delta_i^{\,t-1} s\) to player \(i\): waiting is costly,
and more so for the less patient player. A responder who is indifferent **accepts**.

Find the subgame-perfect equilibrium and return the agreed shares `[share of player 1, share of player 2]`.

**Infinite horizon.** Bargaining can go on forever (a perpetual disagreement gives both 0).
```
rubinstein(d1: float, d2: float) -> list
```

**Finite horizon.** There are at most `rounds` rounds; if the last proposal is rejected, both get 0.
```
finite_bargaining(d1: float, d2: float, rounds: int) -> list
```

In both games the equilibrium agreement happens immediately, in round 1.

### Example
```
rubinstein(0.9, 0.9)              -> [0.5263157895, 0.4736842105]     # 10/19 and 9/19
rubinstein(0.5, 0.8)              -> [0.3333333333, 0.6666666667]
finite_bargaining(0.9, 0.9, 1)    -> [1.0, 0.0]                       # take it or leave it
finite_bargaining(0.9, 0.9, 2)    -> [0.1, 0.9]
finite_bargaining(0.9, 0.9, 3)    -> [0.91, 0.09]
```
With two rounds, player 2 would take the whole pie in round 2, worth 0.9 to them today, so player 1 must offer 0.9
now.

### Constraints
- \(0 \le \delta_1, \delta_2 < 1\) for `rubinstein` (one of them can be very close to 1, such as 0.99999).
- \(0 \le \delta_1, \delta_2 \le 1\) and \(1 \le\) `rounds` \(\le 10^6\) for `finite_bargaining`.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Do you solve the finite game by backward induction, and the infinite one by stationarity (what a proposer must
  offer equals the responder's discounted value of proposing next)?
- Can you say where bargaining power comes from (patience, and moving first) and what happens as both discount
  factors approach 1?
- Do you see why the finite answer oscillates with the parity of the horizon and converges to the infinite one?
