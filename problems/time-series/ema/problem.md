---
title: Exponential Moving Average
difficulty: Easy
order: 2
minutes: 10
tags: ema, smoothing, online algorithms
refs: Max Dama on Automated Trading, §4.8 (Toolbox: EMA smoothing, including the aperiodic version)
---
A raw signal jumps around too much to trade. The standard fix is an exponential moving average: keep one number,
and move it a fraction \(\alpha\) of the way toward each new observation.

$$e_0 = x_0, \qquad e_t = e_{t-1} + \alpha\,(x_t - e_{t-1}) \quad (t \ge 1).$$

```
ema(values: list, alpha: float) -> list
```

Return the whole smoothed series \([e_0, \dots, e_{n-1}]\), the same length as the input; `[]` for empty input.

### Example
```
ema([1, 2, 3], 0.5)        -> [1.0, 1.5, 2.25]
ema([10, 0, 0, 0], 0.5)    -> [10.0, 5.0, 2.5, 1.25]
ema([3, -1, 4], 1.0)       -> [3.0, -1.0, 4.0]       # alpha = 1 just copies the input
```

### Follow-up 1: choosing alpha from a half-life
Nobody thinks in \(\alpha\). The natural knob is how fast old data is forgotten: once an observation has entered the
average, the weight it carries shrinks by the same factor at every later step. Return the \(\alpha\) for which that
weight has dropped to exactly **half** after \(h\) further steps (\(h > 0\), not necessarily an integer).

```
alpha_from_half_life(h: float) -> float
```
```
alpha_from_half_life(1)    -> 0.5
alpha_from_half_life(0.5)  -> 0.75
```

### Follow-up 2: irregular timestamps
Ticks do not arrive on a grid. Observation \(x_i\) arrives at time \(t_i\), with \(t_0 < t_1 < \dots\), and the
average should forget at a constant rate per unit of **time**, set by a time scale \(\tau > 0\). Use exactly this
convention:

$$e_0 = x_0, \qquad w_i = 1 - \exp\!\Big(-\frac{t_i - t_{i-1}}{\tau}\Big), \qquad e_i = e_{i-1} + w_i\,(x_i - e_{i-1}).$$

```
ema_irregular(values: list, times: list, tau: float) -> list
```
```
ema_irregular([1, 2, 4, 3], [0, 1, 1.5, 4], 2.0)
    -> [1.0, 1.3934693402873666, 1.9700318811161754, 2.7049091933267175]
```

The gaps are 1, 0.5 and 2.5, so the weights are \(1 - e^{-0.5}\), \(1 - e^{-0.25}\) and \(1 - e^{-1.25}\). You will
often see the shortcut \(w_i = (t_i - t_{i-1})/\tau\). It is only the first-order approximation, valid when the gap
is tiny compared with \(\tau\), and it does not pass here.

### Constraints
- \(0 < \alpha \le 1\); \(0 \le n \le 10^4\); `times` has the same length as `values` and is strictly increasing.
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you unroll the recursion and say what weight each past observation carries, and why they sum to 1?
- Can you convert between \(\alpha\), a half-life, and an "equivalent window", and say how much lag the smoothing adds?
- Do you see why the irregular version needs an exponential in the time gap, and what breaks if you use the
  linear shortcut after a long gap?
