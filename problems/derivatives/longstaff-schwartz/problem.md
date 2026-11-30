---
title: Longstaff–Schwartz from Given Paths
difficulty: Hard
order: 22
minutes: 45
tags: longstaff-schwartz, american options, least squares, monte carlo
---
Monte Carlo is natural for many assets and path-dependent payoffs, but it runs forward in time, while early
exercise is decided backwards: you exercise when the payoff beats the value of continuing, and that value is a
conditional expectation you do not have. Longstaff and Schwartz estimate it by regressing, across simulated paths,
what continuing actually paid on functions of the current state. Implement it exactly as specified below, so that
your answer matches to the last digit.

**Setting.** An American put with strike \(K\), exercisable at the dates \(t_j = j\,dt\), \(j = 1, \dots, N\) (and
immediately at \(t_0\)); continuously compounded rate \(r\). `paths` is a list of \(M\) paths, each a list of the \(N\)
prices at \(t_1, \dots, t_N\) (the common start \(S_0\) is not repeated).

**Algorithm.**
1. Each path starts with cash flow \((K - S_{t_N})^+\) paid at \(t_N\) (no cash flow if that is 0).
2. For \(j = N - 1\) down to 1:
   - take the paths that are **in the money** at \(t_j\) (\(K - S_{t_j} > 0\)); if they have fewer than three
     distinct prices, skip this date;
   - regress \(Y\) = each such path's current cash flow discounted to \(t_j\) (0 if it has none) on the basis
     \(1, x, x^2\) with \(x = S_{t_j}/K\), by ordinary least squares;
   - on those paths, exercise where \(K - S_{t_j}\) is **strictly greater** than the fitted value: the path's cash flow
     becomes \(K - S_{t_j}\), paid at \(t_j\), replacing any later one.
3. The estimate is the average over all paths of the cash flow discounted to \(t_0\) (discount \(e^{-r\,dt\,j}\) for a
   cash flow at \(t_j\)), and the price is the larger of that and \(K - S_0\).

```
lsm_put(S0, K, r, dt, paths) -> float
lsm_stopping(S0, K, r, dt, paths) -> list     # per path, the index j of its cash flow date, 0 if it has none
```

### Example
The classic eight-path example: \(S_0 = 1\), \(K = 1.10\), \(r = 0.06\), \(dt = 1\), three dates.
```
paths = [[1.09, 1.08, 1.34], [1.16, 1.26, 1.54], [1.22, 1.07, 1.03], [0.93, 0.97, 0.92],
         [1.11, 1.56, 1.52], [0.76, 0.77, 0.90], [0.92, 0.84, 1.01], [0.88, 1.22, 1.34]]
lsm_put(1.0, 1.1, 0.06, 1.0, paths)        -> 0.1144343...
lsm_stopping(1.0, 1.1, 0.06, 1.0, paths)   -> [0, 0, 3, 1, 0, 1, 1, 1]
```

### Follow-up: out of sample
The in-sample estimate uses the same paths to choose and to value the rule, so it is biased upward. Fit the
regressions on `train` (same algorithm), then apply the fitted rule to the independent paths `test`: on each test
path exercise at the first date \(j < N\) where it is in the money and \(K - S_{t_j}\) beats the fitted continuation of
that date (dates skipped in training never exercise), else at \(t_N\) if in the money. Return the average discounted
cash flow over the test paths (no comparison with \(K - S_0\)).

```
lsm_out_of_sample(S0, K, r, dt, train, test) -> float
```

### Constraints
- \(1 \le N \le 60\), \(1 \le M \le 4000\), \(M \cdot N \le 10^5\); prices positive; \(0 \le r \le 0.15\), \(0 < dt \le 1\).
- Answers are compared with a relative tolerance of \(10^{-9}\) and an absolute tolerance of \(10^{-12}\); stopping
  indices exactly. Test paths are generic: no exercise decision is within \(10^{-9}\) of a tie.

### What the interviewer is probing
- Do you regress on in-the-money paths only, on realised discounted cash flows (not on fitted values), and update
  the cash flows correctly when a path exercises earlier?
- Do you know why the in-sample estimate is biased high and the out-of-sample one low?
- Can you keep a least-squares fit well conditioned (scale the regressor) and handle a degenerate date?
