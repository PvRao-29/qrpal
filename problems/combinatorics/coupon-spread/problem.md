---
title: Collecting Coupons Before a Deadline
difficulty: Medium
order: 14
minutes: 25
tags: coupon collector, inclusion-exclusion, numerical stability
---
Every draw gives one of \(n\) coupon types, each with probability \(1/n\), independently. Let \(T\) be the number of draws
until every type has been seen at least once. Its mean, \(n H_n\), is the famous part; here you need its spread and
its distribution.

```
variance_draws(n: int) -> float       # Var T
prob_done_by(n: int, m: int) -> float  # P(T <= m): all n types seen within m draws
prob_done_at(n: int, m: int) -> float  # P(T = m): the last new type arrives exactly at draw m
```

### Example
```
variance_draws(2)       -> 2.0
variance_draws(6)       -> 38.99          # a fair die: sd about 6.2 rolls around the mean of 14.7
prob_done_by(3, 3)      -> 0.2222...      # 3! / 3^3
prob_done_by(6, 10)     -> 0.2718121...
prob_done_at(6, 10)     -> 0.0827689...
prob_done_by(6, 5)      -> 0.0
```

### Follow-up: unequal probabilities
Type \(i\) now has probability `probs[i]`. Return \(\mathrm{Var}\,T\).

```
variance_unequal(probs: list) -> float
```

```
variance_unequal([0.5, 0.5])   -> 2.0
variance_unequal([1.0])        -> 0.0
```

### Constraints
- `variance_draws`: \(1 \le n \le 10^6\).
- `prob_done_by`, `prob_done_at`: \(1 \le n \le 200\), \(0 \le m \le 5000\). Some answers are tiny (\(200!/200^{200} \approx 10^{-85}\))
  and all are checked to a relative tolerance of \(10^{-9}\) with **no** absolute tolerance. The textbook alternating
  sum loses every digit here in floating point: either make it exact or find a formula that never subtracts.
- `variance_unequal`: 1 to 12 types, each probability at least 0.01, summing to 1. Relative tolerance \(10^{-9}\).

### What the interviewer is probing
- Do you decompose \(T\) into independent geometric waits and add their variances (and know why you may)?
- For the deadline: can you count "all types seen" by inclusion-exclusion, and do you recognise when an
  alternating sum is numerically useless? What stable alternative does the structure of the process give you?
- For unequal probabilities, can you get the second moment from the tail probabilities without the distribution?
