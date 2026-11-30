---
title: Boosting Stumps
difficulty: Hard
order: 11
minutes: 40
timeout: 10
tags: boosting, trees, shrinkage
refs: MIT Quant Bible, §4.3 (forward stagewise regression: the same fit-the-residual loop for a linear model); Max Dama on Automated Trading, §4.9 (Machine Learning: nonlinear methods and the voodoo spectrum) and §5.4 (Optimization: overfitting)
---
Gradient boosting builds a predictor as a sum of many weak ones, each fitted to what the earlier ones still get
wrong. Implement it for squared error, one numeric feature, and the weakest tree there is: a **stump**, one split
with a constant on each side.

`x` holds the feature for \(n\) training rows and `y` their targets. The model after \(m\) rounds is a function
\(F_m\), built like this:

- **Round 0.** \(F_0(v) = \bar y\), the mean of `y`, for every \(v\).
- **Round \(m = 1, 2, \dots\)**
  1. Compute the residuals \(r_i = y_i - F_{m-1}(x_i)\).
  2. Fit a stump \(h_m\) to the pairs \((x_i, r_i)\) by the rule of *The Best Split*, applied to the residuals:
     the candidate thresholds are the midpoints between consecutive distinct sorted values of `x`; a row goes
     left if \(x_i < t\) and right if \(x_i \ge t\); choose the \(t\) minimising the total within-side squared
     error of the residuals; exact ties go to the smallest threshold. Then
     \(h_m(v)\) is the mean residual of the left training rows if \(v < t\), and of the right training rows if
     \(v \ge t\).
  3. Update \(F_m(v) = F_{m-1}(v) + \eta\, h_m(v)\), where \(\eta\) is `learning_rate`.
- If `x` has fewer than two distinct values no stump can be fitted, and the model stays at \(F_0\).

Return the predictions of \(F_{\text{rounds}}\) at each point of `x_new`. A new point that falls exactly on a
threshold goes **right**, like a training row would.

```
boost_predict(x: list, y: list, rounds: int, learning_rate: float, x_new: list) -> list
```

### Example
```
x = [1, 2, 3, 4]      y = [1, 1, 5, 5]

boost_predict(x, y, 0, 0.5, [0, 10])      -> [3.0, 3.0]            # the mean
boost_predict(x, y, 1, 0.5, [0, 2.5, 10]) -> [2.0, 4.0, 4.0]       # split at 2.5; stump = -2 | +2; half of it added
boost_predict(x, y, 1, 1.0, [2, 3])       -> [1.0, 5.0]

x = [1, 2, 3]         y = [1, 2, 6]

boost_predict(x, y, 2, 1.0, [1, 2, 3])        -> [1.0, 1.75, 6.25]
boost_predict(x, y, 2, 1.0, [0, 1.5, 2.5, 9]) -> [1.0, 1.75, 6.25, 6.25]
```
In the last pair: the residuals about the mean 3 are \((-2, -1, 3)\). Round 1 splits at 2.5 with stump
\(-1.5 \mid 3\), giving fitted values \((1.5, 1.5, 6)\) and residuals \((-0.5, 0.5, 0)\). Round 2 splits at 1.5 with
stump \(-0.5 \mid 0.25\).

### Follow-up: the training curve
Return the training mean squared error \(\tfrac1n \sum_i (y_i - F_m(x_i))^2\) after \(m = 0, 1, \dots,\) `rounds`
rounds: always `rounds + 1` numbers. (If no stump can be fitted they are all equal.)

```
training_mse_path(x: list, y: list, rounds: int, learning_rate: float) -> list
```

```
training_mse_path([1, 2, 3, 4], [1, 1, 5, 5], 3, 0.5) -> [4.0, 1.0, 0.25, 0.0625]
training_mse_path([1, 2, 3], [1, 2, 6], 2, 1.0)       -> [4.666667, 0.166667, 0.041667]
```

Before you trust your code, decide on paper whether this sequence can ever go up, and by how much it drops in a
round.

### Constraints
- \(1 \le n \le 2000\), \(0 \le\) `rounds` \(\le 200\), \(0 < \eta \le 1\), `x_new` has between 1 and 50 points.
- The largest hidden tests have \(n = 2000\) and 200 rounds. Refitting each stump by re-scanning the rows for
  every candidate threshold (\(O(n^2)\) per round) will not finish inside the 10-second limit. Aim for
  \(O(n \log n + \text{rounds} \cdot n)\).
- Numbers are checked to a relative tolerance of \(10^{-6}\) (absolute \(10^{-9}\) near zero).
- Rounding never decides a test. In every round where the choice of split matters, either the best candidate
  wins by a clear margin or the tie is exact on small integers. No point of `x_new` sits within rounding distance
  of a threshold unless that threshold is an exact binary fraction (as in the examples).

### What the interviewer is probing
- Do you see why each round fits the **residuals**, and in what sense that is a gradient step?
- Can you carry the model as something you can evaluate at new points, not only as fitted values on the training
  rows?
- What does the learning rate do to one round, and what does it do to the final model? Why is a small rate with
  many rounds preferred to a rate of 1 with few?
- Training error only ever falls. So what stops you, and how do you choose that point for financial data?
