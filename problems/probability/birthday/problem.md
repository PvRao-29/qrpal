---
title: Birthday Pairs and Birthmates
difficulty: Medium
order: 7
minutes: 20
tags: combinatorics, complement, approximation
refs: Zhou, ch. 4.2 (Birthday problem); Mosteller, problem 31 (Birthday pairings), problem 32 (Finding your birthmate), problem 33 (Relating the birthday pairings and birthmate problems)
---
Assume birthdays are independent and equally likely to fall on any of \(d\) days.

In a room of \(n\) people, what is the probability that at least two of them share a birthday? And how many
people does it take for that probability to reach a level \(q\)?

```
prob_shared(n: int, d: int) -> float     # P(at least two of the n people share a birthday)
min_people(d: int, q: float) -> int      # the smallest n with prob_shared(n, d) >= q
```

### Example
```
prob_shared(23, 365)   -> 0.50729...
prob_shared(400, 365)  -> 1.0
min_people(365, 0.5)   -> 23
min_people(365, 1.0)   -> 366     # certainty takes d + 1 people
```

### Follow-up: someone with *your* birthday
Now you walk into a room of \(n\) other people. What is the probability that at least one of them has the same
birthday as **you**, and how many others does it take for that probability to reach \(q\)?

```
prob_birthmate(n: int, d: int) -> float              # P(at least one of the n others shares your birthday)
min_people_birthmate(d: int, q: float) -> int | None # the smallest such n, or None if no n is enough
```

```
min_people_birthmate(365, 0.5) -> 253
min_people_birthmate(365, 1.0) -> None    # never certain, however full the room
```

### Constraints
- \(2 \le d \le 10^5\), \(1 \le n \le 10^6\), \(0 < q \le 1\)
- \(q = 1\) asks for certainty. Return exactly what the examples show (\(d + 1\), and `None` for the birthmate
  version); do not wait for a floating-point product to reach zero. Every other test has \(q \le 0.99\).
- Probabilities are checked to a relative tolerance of \(10^{-9}\). The two `min_` functions must return the
  exact integer; no test is a knife edge (the probability at the answer, and at one person fewer, is never
  within \(10^{-7}\) of \(q\)).

### What the interviewer is probing
- Do you go through the complement, building "no match yet" one person at a time?
- Can you explain why 23 is enough: you are counting pairs, not people?
- Do you keep "some pair matches" and "somebody matches me" apart, and can you say why the second needs 253
  people rather than 365/2?
