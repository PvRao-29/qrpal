"""k-nearest-neighbour regression and its smooth cousin, the Gaussian kernel smoother.

knn_predict. Compute the squared Euclidean distance from x0 to every training row (the square root is
monotone, so it is not needed for ranking), sort the row indices by (distance, index) so that ties go to the
lower index, and average the targets of the first k.

    yhat(x0) = (1/k) * sum of y_i over the k nearest rows.

k = 1 copies the nearest target (zero training error, high variance); k = n returns the mean of y for every
x0 (no variance from the choice of neighbours, all bias). In between, each prediction averages k targets, so
its noise variance is sigma^2 / k and the fit behaves like a model with about n / k free parameters.

kernel_predict. Every row gets the weight w_i = exp(-d_i^2 / (2 h^2)) and the prediction is the weighted mean
sum(w_i y_i) / sum(w_i). h plays the role of k: h -> infinity gives equal weights (the mean of y), h -> 0
puts all the weight on the nearest row. exp() underflows to exactly 0.0 once its argument is below about
-745; if that happens to every weight the weighted mean is 0/0 and the function returns None.

Time O(n d + n log n) for knn (O(n d) with a selection algorithm), O(n d) for the kernel. Space O(n).
"""
import math


def _sq_dist(row, x0):
    return sum((a - b) ** 2 for a, b in zip(row, x0))


def knn_predict(X: list, y: list, x0: list, k: int) -> float:
    d2 = [_sq_dist(row, x0) for row in X]
    nearest = sorted(range(len(X)), key=lambda i: (d2[i], i))[:k]
    return sum(y[i] for i in nearest) / k


def kernel_predict(X: list, y: list, x0: list, bandwidth: float):
    # Divide every weight by the largest one (subtract the smallest squared distance in the exponent): the ratio is
    # unchanged, the largest weight becomes 1, and nothing underflows to 0/0 when x0 is far from every row.
    d2 = [_sq_dist(row, x0) for row in X]
    m = min(d2)
    w = [math.exp(-(d - m) / (2.0 * bandwidth * bandwidth)) for d in d2]
    return sum(wi * yi for wi, yi in zip(w, y)) / sum(w)
