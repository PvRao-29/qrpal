---
title: Collecting Every Face
difficulty: Easy
order: 3
minutes: 10
tags: coupon collector, geometric waits, inclusion-exclusion
refs: Conroy, A Collection of Dice Problems, problems 9, 12 and 33; Zhou, ch. 4.5 (Coupon collection); Mosteller, problem 14 (Collecting coupons)
---
You roll a fair \(n\)-sided die until every one of its \(n\) faces has come up at least once. How many rolls do
you expect to make?

```
expected_rolls_all_faces(n: int) -> float
```

### Example
```
expected_rolls_all_faces(1) -> 1.0
expected_rolls_all_faces(2) -> 3.0     # one roll, then wait for the other face: 1 + 2
expected_rolls_all_faces(6) -> 14.7
```

### Follow-up: a fixed number of rolls
Turn the question around. You roll the die exactly `rolls` times. How many **distinct** faces do you expect to
have seen?

```
expected_distinct(n: int, rolls: int) -> float
```

```
expected_distinct(6, 1)  -> 1.0
expected_distinct(6, 2)  -> 1.8333333333    # 11/6: the second roll is new with probability 5/6
expected_distinct(6, 10) -> 5.0309665027
expected_distinct(6, 0)  -> 0.0
```

### Stretch: unequal probabilities
(Harder, and optional: the stretch tests run only on Submit.) Now the coupons are not equally likely. Each
draw is coupon type \(i\) with probability `probs[i]`, independently of the other draws. Return the expected
number of draws until every type has been drawn at least once.

```
expected_draws(probs: list[float]) -> float
```

```
expected_draws([0.5, 0.5])   -> 3.0
expected_draws([0.25, 0.75]) -> 4.3333333333    # 13/3
```
For the eleven possible sums of two ordinary dice (`probs` = 1/36, 2/36, ..., 6/36, ..., 2/36, 1/36) the answer
is 61.2173847640.

### Constraints
- \(1 \le n \le 10^5\), \(0 \le\) `rolls` \(\le 10^6\)
- `probs` has between 1 and 12 entries, each strictly positive, and they sum to 1 (up to floating-point
  rounding).
- Answers are checked to a relative tolerance of \(10^{-9}\), so compute the expectation exactly; the
  \(n \ln n\) approximation and simulations will not pass.

### What the interviewer is probing
- Do you split the wait into stages ("waiting for the next new face"), each a geometric wait?
- Do you switch to indicators for the fixed-rolls version rather than reusing the stage argument?
- With unequal probabilities the stages stop working. Can you find another route (the maximum of several
  waiting times, or a state for the set collected so far)?
