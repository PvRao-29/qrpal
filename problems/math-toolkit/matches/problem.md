---
title: Letters and Envelopes
difficulty: Medium
order: 5
minutes: 20
tags: counting, inclusion-exclusion, derangements
refs: Mosteller, problem 45 (Average number of matches) and problem 46 (Probabilities of matches); Zhou, ch. 4.2 (Application letters)
---
You write \(n\) letters and address \(n\) envelopes, one for each letter. Then you put the letters into the
envelopes completely at random, one letter per envelope, every one of the \(n!\) assignments equally likely. A
**match** is a letter that ends up in its own envelope.

```
derangements(n: int) -> int                           # number of assignments with no match at all
prob_no_match(n: int) -> float                        # probability of no match
prob_exactly_k_matches(n: int, k: int) -> float       # probability of exactly k matches
```

By convention `derangements(0)` is 1 (there is one way to do nothing, and it has no match).

### Example
With \(n = 3\) letters there are 6 assignments: one has three matches, three have exactly one match, two have none.

```
derangements(3)               -> 2
derangements(4)               -> 9
prob_no_match(3)              -> 0.3333333333...
prob_exactly_k_matches(3, 1)  -> 0.5
prob_exactly_k_matches(3, 2)  -> 0.0        # if two letters are right, so is the third
prob_exactly_k_matches(3, 3)  -> 0.1666666666...
```

### Follow-up: mean and variance
Let \(M\) be the number of matches. Return its expected value and its variance (the variance of the
distribution of \(M\) itself, not an estimate from a sample).

```
expected_matches(n: int) -> float
variance_matches(n: int) -> float
```

Derive both without summing over the distribution: write \(M\) as a sum of indicator variables. The answers are
remarkably simple, but check small \(n\) before you trust a pattern.

### Constraints
- `derangements`: \(0 \le n \le 150\); the result is an exact integer, far beyond float range for large \(n\).
- Everything else: \(1 \le n \le 150\) and \(0 \le k \le n\).
- Probabilities are checked to a relative tolerance of \(10^{-9}\). Quoting the famous limit is not accurate
  enough for small \(n\).

### What the interviewer is probing
- Can you count "none of these events happen" (inclusion-exclusion, or a recursion) rather than guess \(1/e\)?
- Do you reduce "exactly \(k\) matches" to the no-match count on a smaller problem?
- Do you use indicators and linearity for the mean, and handle the dependence between indicators for the variance?
