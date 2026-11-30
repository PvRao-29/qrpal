---
title: The Drunk Passenger
difficulty: Medium
order: 4
minutes: 20
tags: symmetry, conditional probability, linearity of expectation
refs: Zhou, ch. 4.1 (Drunk passenger); Bester, Interview Primer, §2.1 (Air Force One)
---
A flight has \(n\) seats and \(n\) passengers. Passenger \(i\) holds the ticket for seat \(i\), and they board
in the order \(1, 2, \dots, n\).

- Passenger 1 ignores the ticket and sits in a seat chosen uniformly at random from all \(n\) seats (which
  might happen to be seat 1).
- Every later passenger sits in their own seat if it is free. If it is taken, they choose uniformly at random
  among the seats that are still free.

Return the probability that passenger \(k\) ends up sitting in seat \(k\).

```
prob_own_seat(n: int, k: int) -> float
```

### Example
```
prob_own_seat(100, 100) -> 0.5          # the famous one
prob_own_seat(100, 1)   -> 0.01         # passenger 1 lands on seat 1 by luck
prob_own_seat(3, 2)     -> 0.66666...   # passenger 2 only loses out if passenger 1 picks seat 2
```

The last passenger's \(1/2\) is well known. The tests ask about every position in the queue.

### Follow-up: how many people are out of place?
Return the expected number of passengers, passenger 1 included, who end up in a seat that is not their own.

```
expected_wrong_seats(n: int) -> float
```

```
expected_wrong_seats(2) -> 1.0    # half the time the two of them are swapped
expected_wrong_seats(3) -> 1.5
```

### Constraints
- \(1 \le k \le n \le 10^5\)
- Answers are checked to a relative tolerance of \(10^{-9}\), so derive the formula; do not simulate.

### What the interviewer is probing
- Can you find the one event that decides passenger \(k\)'s fate, instead of tracking the whole boarding process?
- Do you see why the last passenger's answer does not depend on \(n\), and what changes for \(k < n\)?
- In the follow-up, do you reach for linearity of expectation once you have each passenger's probability?
