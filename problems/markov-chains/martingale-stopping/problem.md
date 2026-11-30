---
title: Variance of an Exit Time
difficulty: Hard
order: 13
minutes: 50
tags: martingale, random walk, stopping time, gambler's ruin
refs: Zhou, ch. 5.2 (Martingale and random walk) and ch. 5.1 (Gambler's ruin problem); Bester, Interview Primer, question 38; Mosteller, problem 36 (Gambler's ruin)
---
A walk starts at 0 and moves \(+1\) with probability \(p\) or \(-1\) with probability \(q = 1 - p\) at every step,
independently. It stops at \(\tau\), the first time it stands on \(+a\) or on \(-b\), where \(a\) and \(b\) are
positive integers. Gambler's ruin gives the probability of each exit and \(E[\tau]\). This problem asks how
spread out \(\tau\) is: return \(\operatorname{Var}(\tau)\).

### Part 1: the fair walk
Here \(p = 1/2\).

```
exit_time_variance(a: int, b: int) -> float
```

```
exit_time_variance(1, 1)   -> 0.0      # the first step always ends it
exit_time_variance(1, 2)   -> 2.0
exit_time_variance(3, 3)   -> 48.0
exit_time_variance(2, 5)   -> 90.0
```

The barriers go up to \(10^7\), so the walk typically runs for \(10^{14}\) steps and a system with one equation
per position is far too slow. Use optional stopping. \(S_n\) and \(S_n^2 - n\) are martingales; there are
polynomial martingales of degree 3 and 4 in \(S_n\) as well (with coefficients that depend on \(n\)), and finding
them is part of the problem. You will also need to know how \(E[\tau]\) splits between the two exits, that is
\(E[\tau;\, S_\tau = a]\) and \(E[\tau;\, S_\tau = -b]\).

### Follow-up: with a drift
Now \(p \ne 1/2\).

```
biased_exit_time_variance(a: int, b: int, p: float) -> float
```

```
biased_exit_time_variance(1, 1, 0.7)   -> 0.0
biased_exit_time_variance(2, 1, 0.6)   -> 1.911357...   # 690/361
biased_exit_time_variance(3, 2, 0.4)   -> 17.700411...  # 788040/44521
biased_exit_time_variance(5, 5, 0.6)   -> 203.305785... # 24600/121
```

The polynomial martingales of Part 1 no longer close up, because \(S_\tau - (p - q)\tau\) involves \(\tau\) itself.
Work with \(r = q/p\) instead. From gambler's ruin you have \(r^{S_n}\) and \(S_n - (p - q)n\). Two more help:

- \(r^{S_n}\big(S_n + (p - q)\,n\big)\) is a martingale. Check it, and see what it says about how \(E[\tau]\) splits
  between the two exits.
- \(\big(S_n - (p - q)n\big)^2 - 4pq\,n\) is a martingale (the variance of one step is \(4pq\)).

### Constraints
- \(1 \le a, b \le 10^7\).
- Follow-up: \(0.01 \le |p - 1/2| \le 0.49\). For barriers this large, powers such as \(r^a\) overflow or underflow
  a float. Mirroring the walk (swap \(a\) with \(b\) and \(p\) with \(q\)) does not change \(\tau\), so you can always
  arrange for every power of \(r\) you use to lie between 0 and 1.
- Answers are checked to a relative tolerance of \(10^{-9}\) (and \(10^{-9}\) absolute, for the zero variance at
  \(a = b = 1\)).

### What the interviewer is probing
- Can you produce the degree-3 and degree-4 martingales (by hand, or from the coefficients of
  \(e^{\theta S_n}/\cosh^n\theta\)), and stop them at \(\tau\)?
- \(S_\tau\) takes only two values. Do you use that to split every mixed moment, such as \(E[\tau S_\tau^2]\), into
  two unknowns \(E[\tau; \text{exit at } a]\) and \(E[\tau; \text{exit at } -b]\)?
- With drift: do you see where the extra martingale comes from (a derivative of the exponential martingale), and
  can you keep the formula finite when the barriers are \(10^7\) away?
