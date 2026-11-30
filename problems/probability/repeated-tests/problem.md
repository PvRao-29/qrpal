---
title: Test, Then Test Again
difficulty: Easy
order: 2
minutes: 10
tags: bayes, likelihood ratio, base rates
refs: Bester, Interview Primer, question 15; MIT Quant Bible, §2.1; Max Dama on Automated Trading, §3.2
---
A condition affects a fraction `prevalence` of a population. A diagnostic test for it is described by two numbers:

- **sensitivity** = P(test is positive | the person has the condition)
- **specificity** = P(test is negative | the person does not have it)

A person picked at random from the population is tested several times. Given the person's true status, the
tests are independent of one another (the same person can test positive once and negative the next time).
`results` lists the outcomes in order: `True` for a positive, `False` for a negative.

Return the probability that the person has the condition, given all the results.

```
posterior_after_tests(prevalence: float, sensitivity: float, specificity: float, results: list[bool]) -> float
```

### Example
```
posterior_after_tests(0.01, 0.8, 0.9, [True])           -> 0.07476...   # 8/107, not 0.8
posterior_after_tests(0.01, 0.99, 0.99, [True])         -> 0.5
posterior_after_tests(0.01, 0.99, 0.99, [True, True])   -> 0.99
posterior_after_tests(0.2, 0.9, 0.8, [])                -> 0.2          # no results yet: the prevalence
```

### Follow-up: how many positives before you believe it?
Suppose every test comes back positive. What is the smallest number of positive results in a row (starting
from no results at all) after which the posterior is at least `target`?

```
positives_needed(prevalence: float, sensitivity: float, specificity: float, target: float) -> int | None
```

- Return `0` if the prevalence alone is already at least `target`.
- Return `None` if no number of positives ever gets there.

```
positives_needed(0.01, 0.99, 0.99, 0.95) -> 2
positives_needed(0.6, 0.9, 0.9, 0.5)     -> 0
positives_needed(0.1, 0.5, 0.5, 0.9)     -> None    # this "test" is a coin flip
```

### Constraints
- \(0 \le\) `prevalence` \(\le 1\); `sensitivity` and `specificity` are strictly between 0 and 1, so every
  sequence of results has positive probability; \(0 <\) `target` \(< 1\); at most 30 results.
- Part 1 is checked to a relative tolerance of \(10^{-9}\). The follow-up answer is an exact integer or `None`.
- No follow-up test sits on a knife edge: the posterior is never within \(10^{-6}\) of `target` at the answer or
  one step before it, and `sensitivity` and `1 - specificity` are either exactly equal as floats (such tests use
  values like 0.5) or differ by at least 0.001.

### What the interviewer is probing
- Do you start from the base rate, or do you say "the test is 99% accurate, so 99%"?
- Do you see that independent evidence multiplies the odds, so the results combine in any order?
- Can you tell when a test cannot move the posterior at all, instead of looping forever?
