---
title: Hedging a Series
difficulty: Medium
order: 6
minutes: 25
tags: dynamic programming, replication, binomial tree
refs: Zhou, ch. 5.3 (World series)
---
Teams A and B play a series of games. The first team to win `wins_needed` games takes the series
(`wins_needed = 4` is a best-of-seven). There are no draws, and A wins each game independently with
probability \(p\).

Return the probability that A wins the series.

```
series_win_prob(p: float, wins_needed: int) -> float
```

### Example
```
series_win_prob(0.5, 4) -> 0.5
series_win_prob(0.6, 4) -> 0.710208
series_win_prob(0.6, 2) -> 0.648       # best of three: win in two, or split the first two and win the third
series_win_prob(0.3, 1) -> 0.3
```

### Follow-up: building the bet you cannot buy
You want a position that ends at exactly **+stake** dollars if A wins the series and **-stake** if B does.
Nobody will take a bet on the series as a whole. What you can do is bet on single games: before each game you
choose an amount \(x\) to put on A at even money (you gain \(x\) if A wins that game and lose \(x\) if B does),
and you may choose a new amount before every game, knowing the score so far. You start with a profit of 0.

Exactly one betting plan ends at ±stake however the games fall. Return the amount it puts on A in the next
game when the score stands at `a_wins` games to `b_wins`, and, as a special case, the bet on the first game:

```
bet_at(wins_needed: int, stake: float, a_wins: int, b_wins: int) -> float
first_game_bet(wins_needed: int, stake: float) -> float      # = bet_at(wins_needed, stake, 0, 0)
```

```
first_game_bet(4, 100)  -> 31.25
bet_at(4, 100, 3, 3)    -> 100.0     # the last game decides everything
bet_at(4, 100, 3, 0)    -> 12.5
```
Notice that \(p\) is not an argument of either function. Be ready to say why.

### Constraints
- \(0 \le p \le 1\), \(1 \le\) `wins_needed` \(\le 30\), `stake` \(> 0\)
- \(0 \le\) `a_wins`, `b_wins` \(<\) `wins_needed` (the series is still undecided)
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you set up the grid of scores and fill it in backwards from the finished series?
- Do you see that the hedge is forced by "what must I be worth after the next game, either way"?
- Can you explain why the true win probability is irrelevant to the hedge, and link that to option pricing?
