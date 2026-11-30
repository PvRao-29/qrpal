---
title: Leading by a Factor
difficulty: Easy
order: 1
minutes: 10
tags: ballot problem, cycle lemma, indicators
---
An election ends with \(a\) votes for A and \(b\) votes for B. The ballots are counted one at a time, in an order
chosen uniformly at random: all \(\binom{a+b}{a}\) sequences of A's and B's are equally likely (ballots for the same
candidate are indistinguishable).

Fix an integer \(k \ge 1\). Say A is **\(k\)-ahead** after a ballot if A's running count is strictly greater than \(k\)
times B's running count at that moment. Return the number of sequences in which A is \(k\)-ahead after **every**
ballot, from the first to the last, and the probability of that event.

```
count_k_ahead(a: int, b: int, k: int) -> int      # exact integer
prob_k_ahead(a: int, b: int, k: int) -> float
```

With \(k = 1\) this is the classical ballot question. Your answer must work for every \(k\).

### Example
```
count_k_ahead(3, 1, 2)   -> 1        # only A A A B: after A A B the count is 2 against 2 x 1
count_k_ahead(3, 1, 1)   -> 2        # A A A B and A A B A
prob_k_ahead(3, 1, 2)    -> 0.25     # 1 of the 4 sequences
prob_k_ahead(5, 2, 2)    -> 0.142857...
prob_k_ahead(4, 2, 2)    -> 0.0      # at the end 4 is not more than 2 x 2
```

### Follow-up: how often is the count level?
Now take the plain count (\(a\) and \(b\) any non-negative integers, all orders equally likely). Return the
expected number of moments, after at least one ballot has been counted, at which the two running counts are
equal. The end of the count is one of those moments when \(a = b\).

```
expected_ties(a: int, b: int) -> float
```

```
expected_ties(1, 1) -> 1.0          # A B and B A are both level after two ballots
expected_ties(2, 2) -> 1.6666...    # 10 level moments over the 6 orders
expected_ties(3, 0) -> 0.0
```

### Constraints
- `count_k_ahead`: \(1 \le a\), \(0 \le b\), \(a + b \le 3000\), \(1 \le k \le 10\). The answer is an exact integer (0
  if the event is impossible); with \(b = 0\) there is exactly one sequence and it qualifies.
- `prob_k_ahead`: \(1 \le a \le 10^{12}\), \(0 \le b \le 10^{12}\), \(1 \le k \le 10\). Relative tolerance \(10^{-9}\).
- `expected_ties`: \(0 \le a, b\), \(1 \le a + b \le 10^6\). Relative tolerance \(10^{-9}\), absolute \(10^{-12}\).
- A table over the running counts is fine for small inputs, but it cannot reach \(10^{12}\) ballots.

### What the interviewer is probing
- Can you turn "always ahead" into a statement about lattice paths and count the good ones in closed form,
  rather than running a dynamic programme?
- Do you know an argument that works for a general factor \(k\), where the reflection trick for \(k = 1\) no longer
  applies directly (rotate the sequence, the cycle lemma)?
- For the follow-up, do you write a count of events as a sum of indicators and get each probability by counting,
  instead of hunting for the distribution of the number of ties?
