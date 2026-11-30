---
title: Craps with n-Sided Dice
difficulty: Medium
order: 6
minutes: 20
tags: conditional probability, law of total probability, dice
refs: Conroy, A Collection of Dice Problems, problems 62 and 63; Mosteller, problem 9 (Craps)
---
A shooter throws two fair \(n\)-sided dice (faces \(1, \dots, n\)) and looks at their sum.

- **First throw.** A sum of \(n+1\) or \(2n-1\) wins immediately. A sum of 2, 3 or \(2n\) loses immediately.
- **Otherwise** the sum thrown becomes the shooter's *point*. The shooter keeps throwing both dice until
  either the point comes up again (**win**) or a sum of \(n+1\) comes up (**lose**). Any other sum in this
  phase is ignored and the shooter throws again.

With \(n = 6\) this is casino craps: 7 or 11 wins on the first throw, 2, 3 or 12 loses, and after a point is
set a 7 loses.

Return the probability that the shooter wins.

```
craps_win_prob(n: int) -> float
```

### Example
```
craps_win_prob(3) -> 0.5555555556    # 5/9
craps_win_prob(6) -> 0.4929292929    # 244/495
```
With three-sided dice the sums run from 2 to 6 and every one of them is decided on the first throw: 4 and 5
win, 2, 3 and 6 lose. Of the 9 equally likely outcomes, 3 give a sum of 4 and 2 give a sum of 5, so the shooter
wins with probability \(5/9\).

### Follow-up: making the point
The first throw has just set a point. Return the probability that the shooter goes on to win.

```
point_win_prob(n: int, point: int) -> float
```

```
point_win_prob(6, 4) -> 0.3333333333    # 1/3
point_win_prob(6, 8) -> 0.4545454545    # 5/11
```
`point` is always a sum that really can become the point: \(4 \le\) `point` \(\le 2n-2\) and
`point` \(\ne n+1\).

### Constraints
- \(3 \le n \le 10^5\) for `craps_win_prob` (with fewer than three faces the winning and losing sums collide);
  \(4 \le n \le 10^5\) for `point_win_prob`
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you condition on the first throw and treat each point as its own small game?
- Do you avoid the infinite series by noticing that only two sums matter once the point is set?
- Can you count the ways to make a sum on two \(n\)-sided dice without listing them?
