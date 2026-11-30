---
title: Ticket Line
difficulty: Medium
order: 8
minutes: 20
tags: random walk, reflection principle, ballot problem, combinatorics
refs: Zhou, ch. 5.2 (Ticket line); Mosteller, problem 22 (The ballot box)
---
Tickets cost $5. In the queue, \(n\) people carry nothing but a single $5 bill and \(m\) people carry nothing but
a single $10 bill; all \((n + m)!\) orders of the queue are equally likely. The cashier starts with an empty
till, so a $10 customer can only be served if a $5 bill taken from an earlier customer is still there to hand
back as change.

Return the probability that the whole queue is served without the cashier ever being short of change.

```
prob_no_stall(n: int, m: int) -> float
```

### Example
```
prob_no_stall(1, 1) -> 0.5          # fine only if the $5 customer is first
prob_no_stall(2, 2) -> 0.3333...    # of the 6 patterns, 5 5 10 10 and 5 10 5 10 work
prob_no_stall(2, 3) -> 0.0          # someone will be left without change
```

### Follow-up: the ballot count
An election ends with \(a\) votes for A and \(b\) votes for B, where \(b < a\). The ballots are counted one at a
time in uniformly random order. Return the probability that A is **strictly** ahead of B after every single
ballot, from the first one to the last.

```
prob_always_ahead(a: int, b: int) -> float
```

```
prob_always_ahead(2, 1) -> 0.3333...    # only A A B works; A B A is tied after two ballots
prob_always_ahead(4, 0) -> 1.0
```

### Constraints
- \(0 \le n, m \le 10^9\) and \(0 \le b < a \le 10^9\). Sizes like these rule out a table over (fives, tens); the
  answer is expected in closed form.
- An empty queue counts as served: `prob_no_stall(0, 0)` is 1.
- A tie is not "ahead": in the follow-up the count must never be level after the first ballot is drawn.
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you translate the story into a \(\pm 1\) path that must stay on one side of a level?
- Can you count the bad paths with a reflection instead of a recursion, and say precisely which paths the
  reflection maps to?
- Do you see that the two parts are the same question with a weak and a strict inequality, and can you get one
  from the other?
