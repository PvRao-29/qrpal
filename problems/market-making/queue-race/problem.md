---
title: The Queue Race
difficulty: Medium
order: 11
minutes: 25
tags: order book, adverse selection, dynamic programming
refs: Max Dama on Automated Trading, §5.3 (Pitfalls: Adverse Selection) and §7.6 (Practical Transaction Costs: adverse selection on limit orders); Zhou, ch. 5.3 (Dynamic Programming: World series)
---
You post a limit order to buy **one share** at the best bid. Under price-time priority you are behind the
`ahead` shares that were already resting at that price. On the other side, `opposite` shares rest at the best
ask.

Model what happens next as a sequence of independent unit events. Each event

- with probability `p` removes **one share from the front of the bid queue** (a market sell arrives, or
  someone in front of you cancels). While there are shares ahead of you, one of them goes. Once there are none,
  the next such event is a market sell that **fills your order**;
- otherwise (probability \(1 - p\)) removes **one share from the ask queue**.

Nobody else joins either queue. The race is over as soon as one of two things happens: your order **fills**, or
the **ask queue is empty**, in which case the price ticks up and away from you and your order is left unfilled.

```
fill_probability(ahead: int, opposite: int, p: float) -> float
```

Return the probability that your order fills.

### Example
```
fill_probability(0, 1, 0.5)  -> 0.5       # you are first and one share is offered: the next event decides
fill_probability(0, 3, 0.5)  -> 0.875     # first in line: you lose only if three ask events come first
fill_probability(1, 3, 0.5)  -> 0.6875    # one share ahead of you: 11/16
fill_probability(2, 3, 0.5)  -> 0.5
```

### Follow-up: how long does it take?
```
expected_events(ahead: int, opposite: int, p: float) -> float
```

Return the expected number of events until the race is over (your order fills or the ask queue empties,
whichever comes first).

```
expected_events(0, 1, 0.3)  -> 1.0     # one event always settles it
expected_events(1, 2, 0.5)  -> 2.5     # over after two events half the time, after three otherwise
```

### Constraints
- \(0 \le\) `ahead` \(\le 200\), \(1 \le\) `opposite` \(\le 200\), \(0 \le p \le 1\).
- With \(p = 0\) the order never fills and with \(p = 1\) it always does; the functions must handle both.
- Answers are checked to a relative tolerance of \(10^{-9}\), so compute them exactly (a closed form or a
  recursion), not by simulation.

### What the interviewer is probing
- Do you find the state? Only two numbers matter: how many bid events you still need and how many ask shares
  are left. And do you count your own share?
- Can you get from the recursion to a closed form, or at least say which classical problem this is?
- Can you say what queue position is worth, and why a fill at the back of a long queue is bad news about the
  next price move?
