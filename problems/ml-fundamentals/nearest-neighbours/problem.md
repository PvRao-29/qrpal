---
title: Nearest Neighbours
difficulty: Easy
order: 3
minutes: 10
tags: nearest neighbours, kernel, bias-variance
refs: MIT Quant Bible, §4.1 (Least Squares and Nearest Neighbors; kernel methods); Max Dama on Automated Trading, §4.9 (Machine Learning: the voodoo spectrum)
---
The simplest model that is not a formula: to predict at a new point, look up the training points most like it and
average what happened there. No coefficients are fitted. The training set **is** the model.

`X` is a list of \(n\) training rows (each a list of \(d\) numbers), `y` the \(n\) training targets, `x0` the point
to predict at (a list of \(d\) numbers). Return the mean target of the `k` training rows closest to `x0`.

```
knn_predict(X: list, y: list, x0: list, k: int) -> float
```

- "Closest" means smallest Euclidean distance \(\sqrt{\sum_j (x_{ij} - x_{0j})^2}\).
- Ties in distance are broken by the **lower row index**: if rows 2 and 5 are equally far and only one fits, row 2
  is taken.

### Example
```
X = [[0], [1], [2], [3]]      y = [1, 3, 2, 7]

knn_predict(X, y, [1.2], 1) -> 3.0       # row 1 is nearest
knn_predict(X, y, [1.2], 2) -> 2.5       # rows 1 and 2
knn_predict(X, y, [1.2], 4) -> 3.25      # k = n: the mean of y, wherever x0 is
knn_predict(X, y, [1.5], 1) -> 3.0       # rows 1 and 2 tie; the lower index wins
knn_predict(X, y, [1.5], 3) -> 2.0       # rows 1, 2, then row 0 beats row 3 on the tie

knn_predict([[0, 0], [3, 4], [1, 1], [6, 8]], [10, 20, 30, 40], [2, 2], 2) -> 25.0     # rows 2 and 1
```

### Follow-up: a smooth version
Nearest neighbours gives the \(k\) chosen rows weight \(1/k\) and every other row weight zero, so the prediction
jumps whenever the set of neighbours changes. A kernel smoother uses every row, with a weight that decays smoothly
with distance. With a Gaussian kernel of width `bandwidth` \(= h > 0\) and \(d_i\) the distance from row \(i\) to `x0`:

$$w_i = \exp\left(-\frac{d_i^2}{2h^2}\right), \qquad \hat y(x_0) = \frac{\sum_i w_i\, y_i}{\sum_i w_i} .$$

```
kernel_predict(X: list, y: list, x0: list, bandwidth: float) -> float
```

Make it work even when `x0` is far from every training row. Then every \(w_i\) can underflow to `0.0` in
floating point, yet the prediction is still perfectly well defined: it is a ratio, and the weights are all
positive. Compute it so that the ratio survives (the same trick as log-sum-exp).

```
kernel_predict([[0], [1]], [0, 10], [0.5], 1)  -> 5.0          # equal distances, equal weights
kernel_predict([[0], [1]], [0, 10], [0], 1)    -> 3.775407     # weights 1 and exp(-1/2)
kernel_predict([[0], [1]], [0, 10], [100], 1)  -> 10.0         # both weights are exp(-about 5000), but row 1 is e^99.5 times heavier
```

### Constraints
- \(1 \le k \le n \le 60\), \(1 \le d \le 4\), \(h > 0\).
- Rounding never decides a test. Where two rows tie for a place, the coordinates are integers or halves, so the
  tie is exact in floating point; everywhere else the competing distances are clearly different. Some kernel
  tests put `x0` so far away that the raw weights underflow.
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you say what \(k\) controls? What is the model at \(k = 1\) and at \(k = n\), and which of those has zero
  training error?
- Roughly how many parameters does a \(k\)-nearest-neighbour fit have, given that nothing is fitted?
- Why does the method degrade as the number of features grows, even with a lot of data?
- Why do the units of each feature matter here, when they do not for least squares?
