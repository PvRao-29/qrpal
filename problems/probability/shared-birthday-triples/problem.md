---
title: Three on the Same Birthday
difficulty: Hard
order: 14
minutes: 45
tags: combinatorics, generating functions, dynamic programming
refs: Mosteller, problem 31 (Birthday pairings), problem 32 (Finding your birthmate), problem 33 (Relating the birthday pairings and birthmate problems), problem 34 (Birthday holidays); Zhou, ch. 4.2 (Birthday problem)
---
Birthdays are independent and equally likely to fall on any of \(d\) days. In a room of \(n\) people, what is
the probability that some day is the birthday of **at least \(m\)** of them?

```
prob_multi_birthday(n: int, d: int, m: int) -> float
```

With \(m = 2\) this is the ordinary birthday problem, where "no shared day" is a simple product. From \(m = 3\)
on there is no product: a day may be used once, twice, up to \(m - 1\) times, and you have to count all the
ways that can happen.

### Example
```
prob_multi_birthday(23, 365, 2)  -> 0.50729...
prob_multi_birthday(88, 365, 3)  -> 0.51106...
prob_multi_birthday(3, 365, 3)   -> 7.50609...e-06   # all three on one day: 1/365^2
prob_multi_birthday(4, 2, 3)     -> 0.625            # 10 of the 16 assignments put three or four on one day
prob_multi_birthday(5, 2, 3)     -> 1.0              # five people cannot fit two-a-day into two days
```

### Follow-up: how many people?
Return the smallest \(n\) for which the probability is at least \(q\).

```
min_people_multi(d: int, m: int, q: float) -> int
```

```
min_people_multi(365, 2, 0.5) -> 23
min_people_multi(365, 3, 0.5) -> 88
min_people_multi(7, 3, 1.0)   -> 15     # certainty takes d * (m - 1) + 1 people
```

### Constraints
- \(1 \le d \le 400\), \(2 \le m \le 6\), \(0 \le n \le 2000\), \(0 < q \le 1\).
- Listing the \(d^n\) assignments is hopeless (\(365^{88} \approx 10^{225}\)). The counts involved are that
  large too, and factorials overflow a float from \(171!\) on, so either use Python's exact integers or keep
  every intermediate quantity on a probability scale.
- Probabilities are checked to a relative tolerance of \(10^{-9}\) (absolute floor \(10^{-12}\)).
- `min_people_multi` must return the exact integer. \(q = 1\) asks for certainty: return \(d(m-1) + 1\)
  directly. Every other test has \(q \le 0.99\), and none is a knife edge (the probability at the answer, and
  at one person fewer, is never within \(10^{-7}\) of \(q\)).
- The whole test run has 20 seconds. A method that needs about \(d \times n \times m\) steps per probability is
  fast enough, provided the follow-up does not recompute everything for each candidate \(n\) one at a time.

### What the interviewer is probing
- Do you go through the complement and say precisely what has to be counted: assignments in which every day
  has fewer than \(m\) people?
- Can you organise that count, for instance one day at a time (how many people take this day, and which
  ones), instead of listing the ways to split \(n\)?
- Do you notice that the numbers are far outside floating-point range and choose your arithmetic on purpose?
- Can you give a quick estimate before computing anything?
