---
title: Taking Turns
difficulty: Easy
order: 2
minutes: 10
tags: geometric series, first-step analysis, conditional probability
refs: Conroy, A Collection of Dice Problems, problems 56 and 58; Max Dama on Automated Trading, §3.2
---
Players A and B take turns making an attempt, and **A goes first**. Each attempt by A succeeds with probability
\(p\); each attempt by B succeeds with probability \(r\); all attempts are independent. The first player to
succeed wins and the game stops.

Return the probability that A wins.

```
first_player_wins(p: float, r: float) -> float
```

### Example
```
first_player_wins(0.5, 0.5)   -> 0.6666666667    # 2/3: take turns flipping a coin, first head wins
first_player_wins(1/6, 1/6)   -> 0.5454545455    # 6/11: take turns rolling a die, first six wins
first_player_wins(5/36, 6/36) -> 0.4918032787    # 30/61: A needs a sum of 6 on two dice, B needs a 7
```

### Follow-up: a lopsided schedule
To make up for going second, B is given a different schedule: A makes **one** attempt, then B makes two in a
row, then A two, then B two, and so on. The order of attempts is

```
A, B, B, A, A, B, B, A, A, B, B, ...
```

Success probabilities are as before and the first success still wins. Return the probability that A wins.

```
staggered_race(p: float, r: float) -> float
```

```
staggered_race(0.5, 0.5)   -> 0.6
staggered_race(5/36, 6/36) -> 0.4575582166    # 10355/22631
```

### Constraints
- \(0 \le p \le 1\), \(0 \le r \le 1\)
- If \(p = 0\), A can never succeed: return 0.0, even when \(r = 0\) as well and the game never ends.
- Answers are checked to a relative tolerance of \(10^{-9}\), so sum the series in closed form rather than
  truncating it or simulating.

### What the interviewer is probing
- Do you use the self-similarity ("if both miss, we are back at the start") instead of grinding out a series?
- Can you put a number on the first-mover advantage, and say which \(r\) would make the game fair?
- In the follow-up, do you pick a state where the game really does restart (the start of A's block of two)?
