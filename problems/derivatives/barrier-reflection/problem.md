---
title: Down-and-Out by Reflection
difficulty: Medium
order: 17
minutes: 30
tags: barrier options, reflection principle, black-scholes
refs: Zhou, ch. 5.4 (Brownian motion; stopping time / first passage time)
---
A down-and-out call is a call that dies the moment the stock touches a barrier \(B\) below the current spot.
It is cheaper than the vanilla call, and how much cheaper is a question about Brownian paths: what is the
distribution of where the stock ends, given that it never went below \(B\)? The reflection principle answers it
with one mirror image.

Black–Scholes dynamics with continuous dividend yield \(q\) and continuously compounded rate \(r\); the barrier is
monitored continuously; there is no rebate. If \(S \le B\) today, the out option is already dead (worth 0) and the
in option is already a vanilla call.

```
down_and_out_call(S, K, B, T, r, q, sigma) -> float
down_and_in_call(S, K, B, T, r, q, sigma) -> float
```

The barrier may be below or above the strike (\(B > K\) is allowed as long as \(B < S\) for a live option).

### Example
```
down_and_out_call(100, 100, 90, 1, 0.05, 0, 0.2)    -> 8.6654716...
down_and_in_call(100, 100, 90, 1, 0.05, 0, 0.2)     -> 1.7851119...
down_and_out_call(100, 90, 95, 0.5, 0.03, 0.01, 0.3) -> 6.1631371...   # barrier above the strike
down_and_out_call(100, 100, 100, 1, 0.05, 0, 0.2)   -> 0.0
```

### Follow-up: the probability of touching
```
barrier_hit_prob(S, B, T, r, q, sigma) -> float     # Q(min over [0, T] of S_t <= B), 1.0 if S <= B
```
```
barrier_hit_prob(100, 90, 1, 0.0, 0.0, 0.2)   -> 0.6296441...
```

### Constraints
- \(1 \le S, K \le 10^4\), \(0.3 \le K/S \le 3\); either \(S \le B\) or \(0.05 \le B/S \le 0.99\); \(0.01 \le T \le 5\),
  \(|r|, q \le 0.1\), \(0.05 \le \sigma \le 1\).
- Prices are compared with a relative tolerance of \(10^{-8}\) and an absolute tolerance of \(10^{-10}\); probabilities
  with \(10^{-9}\) and \(10^{-14}\).

### What the interviewer is probing
- Can you state the reflection principle, and handle the drift with an exponential change of measure?
- Do you know in-out parity, and that it makes one of the two prices free?
- Do you see why the two cases \(B \le K\) and \(B > K\) differ, and why the knock-out is never worth more than the
  vanilla?
