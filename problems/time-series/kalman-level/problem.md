---
title: Tracking a Hidden Level
difficulty: Hard
order: 11
minutes: 45
tags: kalman filter, ema, signal extraction, online algorithms
refs: Max Dama on Automated Trading, §4.8 (Toolbox: EMA smoothing and fast online algorithms); Bester, Interview Primer, question 18 (AR(1)) and appendix C (crib sheet)
---
Why is an EMA a sensible way to smooth, and what should its \(\alpha\) be? Here is the model that answers both.

A fair value \(x_t\) wanders as a random walk, and you only ever see it through noise:

$$x_t = x_{t-1} + w_t, \qquad y_t = x_t + v_t ,$$

where \(w_t\) has variance \(q\) (how fast the level moves) and \(v_t\) has variance \(r\) (how noisy one observation
is). All the \(w\) and \(v\) are independent, normal, mean zero. Before any data your belief about \(x_0\) is normal
with mean \(m_0\) and variance \(p_0\), independent of everything else. Observations \(y_1, y_2, \dots, y_n\) then
arrive one at a time; note that the level takes a step **before each** observation, including the first.

After each observation, report your updated belief about the **current** level: its mean
\(m_t = E[x_t \mid y_1..y_t]\) and its variance \(P_t = \mathrm{Var}(x_t \mid y_1..y_t)\).

```
filter_level(ys: list, q: float, r: float, m0: float, p0: float) -> list    # [[m_1, P_1], ..., [m_n, P_n]]
```

It must run in \(O(n)\): work out how \((m_t, P_t)\) follows from \((m_{t-1}, P_{t-1})\) and \(y_t\) alone. Empty
input gives `[]`.

### Example
```
filter_level([3, 0], 1, 1, 0, 1)      -> [[2.0, 0.6666666666666667], [0.75, 0.625]]
filter_level([3, 3, 3], 0, 1, 0, 1)   -> [[1.5, 0.5], [2.0, 0.3333333333333333], [2.25, 0.25]]
```

In the first call the belief about \(x_1\) before seeing \(y_1\) has variance \(1 + 1 = 2\); the observation has
noise variance 1, so it gets weight \(2/3\). In the second call \(q = 0\): the level never moves and the answer is
the prior pooled with a running average, \((0 + 3 + 3 + 3)/4 = 2.25\).

### Follow-up 1: the EMA hiding inside
Run the filter for a long time and the weight it puts on the newest observation stops changing: it converges to a
constant \(K\) that depends only on \(q\) and \(r\), not on the data or the prior. From then on the filter **is**
an EMA with \(\alpha = K\). Return that limit.

```
steady_state_gain(q: float, r: float) -> float
```
```
steady_state_gain(1, 2)   -> 0.5
steady_state_gain(1, 1)   -> 0.6180339887498949
steady_state_gain(0, 1)   -> 0.0        # a level that never moves: old data is never discounted
```

### Follow-up 2: scoring q and r
To choose \(q\) and \(r\) from data you need the likelihood. Return the natural log of the joint density of
\(y_1, \dots, y_n\) under the model (0.0 for empty input).

```
log_likelihood(ys: list, q: float, r: float, m0: float, p0: float) -> float
```
```
log_likelihood([3], 1, 1, 0, 1)   -> -2.9682446775387277     # y_1 ~ N(0, 3): -0.5 * (ln(6*pi) + 9/3)
```

### Constraints
- \(q \ge 0\), \(r > 0\), \(p_0 \ge 0\), \(0 \le n \le 2000\), \(|y_t| \le 1000\).
- Checked to a relative tolerance of \(10^{-9}\). In the steady-state tests \(10^{-4} \le q/r \le 10^{3}\) or \(q = 0\).
- Standard library only. An \(O(n^3)\) solution that inverts covariance matrices is not what is wanted and will be
  too slow on the largest hidden test.

### What the interviewer is probing
- Can you combine two noisy estimates of the same quantity optimally, and turn that into a recursion with a
  predict step and an update step?
- Do you see that the variance recursion does not depend on the data, so its fixed point gives a constant gain
  and the filter collapses to an EMA whose \(\alpha\) is set by the signal-to-noise ratio \(q/r\)?
- Do you know how the same recursion yields the likelihood (one forecast error at a time), which is how such
  models are fitted?
