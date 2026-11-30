---
title: Majority Vote
difficulty: Medium
order: 7
minutes: 25
tags: dynamic programming, poisson binomial, independence
refs: Bester, Interview Primer, question 13
---
A panel of \(n\) voters has to settle a yes/no question that has a right answer. Voter \(i\) votes for the right
answer with probability `ps[i]`, independently of everybody else. The panel is correct when **strictly more
than half** of its voters are correct. A tie, which can happen when \(n\) is even, does not count as correct.

Return the probability that the panel is correct.

```
prob_majority_correct(ps: list[float]) -> float
```

### Example
```
prob_majority_correct([0.8, 0.8, 0.5])  -> 0.8      # two experts and a coin flipper
prob_majority_correct([0.9, 0.9, 0.9])  -> 0.972
prob_majority_correct([0.5, 0.5])       -> 0.25     # both must be right; one each is a tie
```

### Follow-up: the whole distribution
Return the probability that **exactly** \(k\) of the voters are correct. If \(k < 0\) or \(k > n\), return `0.0`.

```
prob_exactly(ps: list[float], k: int) -> float
```

```
prob_exactly([0.5, 0.5, 0.5, 0.5], 2)  -> 0.375
prob_exactly([0.2, 0.5], 1)            -> 0.5
```

### Constraints
- \(1 \le n = \) `len(ps)` \(\le 2000\), and \(0 \le\) `ps[i]` \(\le 1\)
- The voters are not identical, so the binomial formula does not apply, and \(2^n\) outcomes are far too many
  to list. Aim for \(O(n^2)\) time.
- Answers are checked to a relative tolerance of \(10^{-9}\) (with an absolute floor of \(10^{-12}\) for answers
  that are essentially zero).

### What the interviewer is probing
- Do you work the three-voter case by hand first, and notice that \([p,\ p,\ 1/2]\) comes out to exactly \(p\)?
- When the voters differ, do you find the recursion on "number correct so far" instead of enumerating outcomes?
- Do you deal with even \(n\) and ties on purpose rather than by accident?
