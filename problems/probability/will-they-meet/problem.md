---
title: Will They Meet?
difficulty: Medium
order: 3
minutes: 20
tags: geometric probability, uniform, symmetry
refs: Bester, Interview Primer, question 24 and §2.2 (Stick breaking); Zhou, ch. 4.4 (Meeting probability; Probability of triangle) and ch. 4.1 (N points on a circle); Mosteller, problem 43 (The broken bar)
---
Two friends, A and B, agree to meet at a café at some point during a one-hour window. Each arrives at a time
chosen uniformly at random within the hour, independently of the other. After arriving, A is prepared to wait
`wait_a` hours and then leaves; B waits `wait_b` hours and then leaves. Waits are fractions of an hour, so
`0.25` means fifteen minutes.

They meet if at some moment both are at the café. Concretely: if A arrives first, they meet exactly when B
arrives no later than `wait_a` after A; if B arrives first, exactly when A arrives no later than `wait_b` after B.
(The end of the hour does not send anyone home early; since both arrive within the hour it would not matter.)

```
meeting_probability(wait_a: float, wait_b: float) -> float
```

### Example
```
meeting_probability(0.25, 0.25) -> 0.4375     # both wait 15 minutes: 7/16
meeting_probability(1.0, 0.0)   -> 0.5        # A waits all hour, B not at all: they meet iff A is first
meeting_probability(0.25, 0.5)  -> 0.59375    # 19/32
```

### Follow-up: one dimension up
A stick of length 1 is cut at \(n - 1\) points chosen independently and uniformly along its length, which
leaves \(n\) pieces. Return the probability that the pieces can be used as the sides of a polygon. (A polygon
needs every side to be strictly shorter than all the other sides put together.)

```
polygon_probability(n: int) -> float
```

```
polygon_probability(3) -> 0.25    # the classic triangle
polygon_probability(4) -> 0.5
polygon_probability(2) -> 0.0     # two pieces can never close up
```

### Constraints
- \(0 \le\) `wait_a`, `wait_b` \(\le 1\); \(2 \le n \le 30\)
- Answers are checked to a relative tolerance of \(10^{-9}\). Both parts have closed forms.

### What the interviewer is probing
- Do you turn two independent uniform times into one point in the unit square, and the probability into an area?
- Do you compute the complement (two corner triangles) rather than integrate over the awkward band?
- For the stick: do you restate "makes a polygon" as "no piece is longer than half", and notice that those
  failure events cannot happen together?
