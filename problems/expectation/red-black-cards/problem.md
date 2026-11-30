---
title: Red and Black
difficulty: Hard
order: 12
minutes: 35
tags: optimal stopping, dynamic programming, cards
refs: Zhou, ch. 5.3 (Dynamic card game); Max Dama on Automated Trading, §3.2
---
A deck holds `red` red cards and `black` black cards, shuffled uniformly at random. The cards are turned over
one at a time. Every red card pays you 1 dollar; every black card costs you 1 dollar. Before each card,
including the first, you may **stop**, keeping whatever you have won or lost so far. You know the make-up of
the deck, so you always know how many cards of each colour are still face down.

Playing to maximise your expected final winnings, what is the game worth before the first card is turned?

```
card_game_value(red: int, black: int) -> float
```

### Example
```
card_game_value(1, 1)   -> 0.5
card_game_value(2, 2)   -> 0.6666666667    # 2/3
card_game_value(3, 0)   -> 3.0             # just take every card
card_game_value(0, 5)   -> 0.0             # never start
card_game_value(26, 26) -> 2.6244755490    # a standard deck
```
For one red and one black card: turn the first card. If it is red (probability \(\tfrac12\)) you are up 1 and
only a black card is left, so you stop with 1. If it is black you are down 1 with a red card to come, so you
turn it and finish at 0. The game is worth \(\tfrac12\), although the deck sums to 0.

### Follow-up: bet on the next card
Same shuffled deck, different game. The cards are again turned over one at a time and you watch them go by,
but they pay nothing. At any moment before a card is turned you may say "stop". The next card is then turned,
and you win 1 dollar if it is red and lose 1 dollar if it is black; that ends the game. You have to bet on
some card: if you are still waiting when a single card is left, your bet is on that card.

You can wait until the face-down cards are rich in red before you say stop. Return your expected winnings
under the best possible rule for choosing the moment.

```
next_card_bet_value(red: int, black: int) -> float
```

```
next_card_bet_value(3, 0) -> 1.0
next_card_bet_value(1, 1) -> 0.0
```
With one card of each colour, betting at once is worth 0. Waiting does not help: after a red card only the
black one is left, and after a black card only the red one, so the bet is again worth
\(\tfrac12(-1) + \tfrac12(+1) = 0\).

### Constraints
- \(0 \le\) `red`, `black` \(\le 250\); in the follow-up the deck is not empty.
- Answers are checked to a relative tolerance of \(10^{-9}\) (and an absolute tolerance of \(10^{-9}\) in the
  follow-up, where the answer can be 0), so compute the values exactly rather than simulating a strategy.
- A recursion over the remaining cards is expected; \(O(\text{red} \times \text{black})\) time is plenty.

### What the interviewer is probing
- Do you choose the right state (cards of each colour left) and see that the money already won does not
  affect the decision?
- Do you spot the free lower bound: playing to the end always nets `red - black`, so the value is at least
  \(\max(0, \text{red} - \text{black})\)?
- Can you explain why the option to stop is worth a lot in the first game and exactly nothing in the second?
