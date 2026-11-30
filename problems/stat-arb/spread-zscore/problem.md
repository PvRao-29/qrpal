---
title: Is Today in Its Own Window?
difficulty: Easy
order: 3
minutes: 10
tags: pairs trading, rolling window, normalisation
---
A pairs trader watches the spread \(s_t = y_t - \beta x_t\) between two prices, with a hedge ratio \(\beta\) fixed in
advance, and trades when it is unusually far from its recent average. "Unusually far" is a z-score, and there are
two common conventions for the window it is measured against. Both use only the past, but they give different
numbers.

```
spread_zscores(y: list, x: list, beta: float, window: int, include_today: bool) -> list
```

With \(w\) = `window`, \(m_t\) the mean and \(\mathrm{sd}_t\) the **sample** standard deviation (divisor \(w - 1\)) of the
window \(W_t\):

- `include_today = True`: \(W_t = (s_{t-w+1}, \dots, s_t)\), defined for \(t \ge w - 1\).
- `include_today = False`: \(W_t = (s_{t-w}, \dots, s_{t-1})\), the \(w\) values before today, defined for \(t \ge w\).

Return the list of \(z_t = (s_t - m_t)/\mathrm{sd}_t\), one per index; `None` where the window is not full or
\(\mathrm{sd}_t = 0\).

### Example
```
y = [10, 11, 13, 12, 15, 14];  x = [5, 5, 6, 6, 7, 7];  beta = 2      # spread 0, 1, 1, 0, 1, 0
spread_zscores(y, x, 2, 3, True)   -> [None, None, 0.577, -1.155, 0.577, -0.577]
spread_zscores(y, x, 2, 3, False)  -> [None, None, None, -1.155, 0.577, -1.155]
```
(\(\pm 0.577 = \pm 1/\sqrt 3\), \(\pm 1.155 = \pm 2/\sqrt 3\).) A spread that sits at 1 for three days and jumps to 3 has no
score at all against the flat past window, and only \(2/\sqrt 3\) when today is included.

### Follow-up: how much does including today squash the score?
Take the inclusive window of length \(w\): today plus the \(w - 1\) values before it. Let \(z\) be today's z-score
against those \(w - 1\) values alone (their mean and their sample standard deviation, divisor \(w - 2\)).

```
inclusive_z(z_excluded: float, window: int) -> float   # today's z-score against all w values, as a function of z
max_abs_z(window: int) -> float                        # the largest |z| possible with today inside a window of w
```

```
inclusive_z(1.0, 4)   -> 0.7833494518006403
max_abs_z(4)          -> 1.5
```

### Constraints
- \(0 \le n \le 2000\), \(2 \le w \le 250\) (\(w \ge 3\) for `inclusive_z`), \(|z| \le 10^6\).
- Checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).
- Every test with a flat window has integer prices and an integer \(\beta\), so the spread is exact and a flat
  window has variance exactly zero.

### What the interviewer is probing
- Can you state a window convention precisely and say which one a backtest used?
- Do you see that including today biases the score toward zero and caps it, so an entry threshold of 2 means
  different things under the two conventions (and can be unreachable with a short window)?
- Can you derive the squashing exactly from the mean and variance updates?
