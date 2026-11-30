---
title: At Least One Is Heads
difficulty: Easy
order: 2
minutes: 10
tags: conditional probability, counting, bayes
refs: Max Dama on Automated Trading, §3.2; MIT Quant Bible, §2.1; Zhou, ch. 4.3 (Boys and girls)
---
\(n\) fair coins are flipped behind a curtain. A referee who can see all of them is asked one question, "is at
least one of them heads?", and truthfully answers yes. You learn nothing else.

Return the probability that **all** \(n\) coins are heads. Then do it again for coins that each land heads with
probability \(p\), independently.

```
prob_all_heads_given_one(n: int) -> float
prob_all_given_at_least_one(n: int, p: float) -> float | None
```

If \(p = 0\) the referee could never have said yes, so the question has no answer: return `None`.

### Example
```
prob_all_heads_given_one(2)           -> 0.33333...   # not 1/2
prob_all_heads_given_one(3)           -> 0.14285...   # 1/7
prob_all_given_at_least_one(2, 0.9)   -> 0.81818...   # 9/11
prob_all_given_at_least_one(3, 0.0)   -> None
```

### Follow-up: the other side of the card
A bag holds flat cards of three kinds: `both_a` cards with an A printed on both faces, `mixed` cards with an A
on one face and a B on the other, and `both_b` cards with a B on both faces. One card is drawn uniformly at
random and put on the table with a uniformly random face up. The face you can see is an A.

Return the probability that the hidden face is an A too, or `None` if the bag has no A face at all.

```
prob_other_side_a(both_a: int, mixed: int, both_b: int) -> float | None
```

```
prob_other_side_a(1, 1, 1) -> 0.66666...   # three pancakes: burnt on both sides, on one side, on neither
prob_other_side_a(0, 3, 2) -> 0.0
prob_other_side_a(0, 0, 4) -> None
```

### Constraints
- \(1 \le n \le 50\), \(0 \le p \le 1\) (some tests use a tiny \(p\), such as \(10^{-12}\): keep its digits); the card counts are between 0 and \(10^6\), and the bag is not empty.
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you write down the outcomes that survive the information and renormalise, instead of reasoning "one coin
  is known, the others are free"?
- Do you see that what you see is a **face**, not a card, so the equally likely things are faces?
- Do you notice when the event you are conditioning on cannot happen?
