---
title: Ballots With Many Candidates
difficulty: Medium
order: 21
minutes: 25
tags: young tableaux, hook length formula, ballot problem
---
Candidates \(1, 2, \dots, m\) receive \(a_1 \ge a_2 \ge \dots \ge a_m\) votes. The ballots are counted one by one in a uniformly random
order (every arrangement of the multiset of ballots equally likely). What is the probability that the running counts
stay **weakly ordered** the whole time, \(c_1 \ge c_2 \ge \dots \ge c_m\) after every ballot?

For two candidates this is a ballot problem with ties allowed. For more, the natural objects are **standard Young
tableaux**: given rows of lengths \(\lambda_1 \ge \lambda_2 \ge \dots\) (a *shape*, left-justified), fill the \(n = \sum\lambda_i\) cells with
\(1, \dots, n\) so that numbers increase along each row (left to right) and down each column.

```
tableaux(shape: list) -> int              # number of standard Young tableaux of this shape
prob_ordered_count(votes: list) -> float   # P(counts stay weakly ordered throughout)
```

### Example
```
tableaux([2, 1])               -> 2       # rows (1 2 / 3) and (1 3 / 2)
tableaux([3, 3])               -> 5
tableaux([4, 3, 2, 1])         -> 768
prob_ordered_count([2, 1])     -> 0.6666...   # AAB and ABA, not BAA
prob_ordered_count([2, 1, 1])  -> 0.25
prob_ordered_count([1, 2])     -> 0.0         # the final counts are out of order
```

### Follow-up: all shapes at once
Return the total number of standard Young tableaux with \(n\) cells, summed over every shape.

```
total_tableaux(n: int) -> int
```

```
total_tableaux(3) -> 4        # shapes [3], [2, 1] (two of them), [1, 1, 1]
total_tableaux(6) -> 76
```

### Constraints
- `tableaux`: a list of non-negative integers with \(\sum \le 2000\); zeros are ignored, the empty shape has one (empty)
  tableau, and a list that is not weakly decreasing is not a shape: return 0. Exact integers.
- `prob_ordered_count`: 1 to 10 candidates, \(\sum a_i \le 2000\), each \(a_i \ge 0\). Relative tolerance \(10^{-9}\), no absolute
  tolerance. If the votes are not weakly decreasing the answer is 0.
- `total_tableaux`: \(0 \le n \le 2000\). The number of shapes grows like \(e^{\pi\sqrt{2n/3}}\): you cannot visit them all.

### What the interviewer is probing
- Do you see the bijection between good ballot orders and tableaux (ballot number \(t\) goes into its candidate's row)?
- Do you know the hook length formula, and can you compute hooks correctly from row and column lengths?
- For the follow-up: do you know (or can you discover from small cases) what the total counts, and why?
