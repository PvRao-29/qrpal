---
title: Condition on the First Step
difficulty: Easy
order: 2
minutes: 10
tags: first-step analysis, markov chain, random walk
refs: Zhou, ch. 5.1 (Markov chain); Conroy, A Collection of Dice Problems, problem 1 and Appendix D (Markov Chain Facts)
---
Three small questions, one method. **First-step analysis**: name the situations ("states") you can be in; for each
state \(s\) let \(x_s\) be the answer if you start from \(s\); condition on what the next step does:

$$x_s = (\text{what this step adds}) + \sum_t P(s \to t)\, x_t ,$$

where "what this step adds" is 1 when you count steps and 0 when you want a probability. States where the game
is over have known values. Then solve the equations.

Warm-up (not tested): rolls of a fair die until the first six. One state, \(E = 1 + \tfrac56 E\), so \(E = 6\).

### Part 1
**A before B.** Each round, independently of the others, event A happens with probability \(a\), event B with
probability \(b\) (never both in the same round), and otherwise nothing happens. Return the probability that A
happens before B.

```
prob_before(a: float, b: float) -> float
```

```
prob_before(1/6, 1/2)    -> 0.25        # a die shows a six before any odd number
prob_before(3/36, 6/36)  -> 0.3333...   # two dice: a sum of 4 before a sum of 7
prob_before(0.2, 0.0)    -> 1.0         # B can never happen
```

**Both faces.** A coin lands heads with probability \(p\). Return the expected number of tosses until you have
seen at least one head **and** at least one tail.

```
expected_until_both(p: float) -> float
```

```
expected_until_both(0.5) -> 3.0
expected_until_both(0.9) -> 10.111...   # 1 + 9 + 1/9
```

### Follow-up: across a path
A walker stands on the points \(0, 1, \dots, n\) and starts at 0. From 0 it always steps to 1 (a wall). From any
\(k\) with \(0 < k < n\) it steps to \(k + 1\) with probability \(p\) and to \(k - 1\) with probability \(1 - p\).
Return the expected number of steps until it first stands on \(n\).

```
expected_crossing(n: int, p: float) -> float
```

```
expected_crossing(1, 0.3)   -> 1.0      # the first step is forced
expected_crossing(3, 2/3)   -> 5.5
expected_crossing(4, 0.5)   -> 16.0
```

You can write \(n\) equations, one per point, and solve them. There is a shorter way: to reach \(n\) the walker
must first reach 1, then 2, and so on. Let \(t_k\) be the expected time to get from \(k\) to \(k + 1\) and
condition on the first step out of \(k\).

### Constraints
- `prob_before`: \(a, b \ge 0\), \(0 < a + b \le 1\).
- `expected_until_both`: \(0 < p < 1\).
- `expected_crossing`: \(1 \le n \le 2000\), \(0 < p \le 1\); the tests keep the answer below \(10^{12}\).
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you set up states and one equation per state, rather than adding up cases until you run out of patience?
- In "A before B", do you see that the rounds where nothing happens do not matter at all?
- For the path: do you break a long trip into one-level crossings, and do you recognise \(n^2\) for the fair walk?
