"""Online (exponentially weighted) regression through the origin.

Keep three exponentially weighted second moments, with the means assumed to be zero:

    var_x <- var_x + w * (x^2 - var_x)      (an EMA of x^2)
    cov   <- cov   + w * (x*y - cov)        (an EMA of x*y)
    var_y <- var_y + w * (y^2 - var_y)      (an EMA of y^2)

each started at the first observation's value. Unrolled, observation j steps back has weight w * (1 - w)^j, so
beta = cov / var_x is exactly weighted least squares of y on x with no intercept and geometric weights:
it minimises sum_j weight_j * (y_j - beta * x_j)^2.

    corr         = cov / sqrt(var_x * var_y)
    residual_var = var_y * (1 - corr^2) = var_y - cov^2 / var_x       (the weighted mean squared residual)

Time O(1) per call, space O(1): no history is stored.
"""
import math


class OnlineRegression:
    def __init__(self, weight):
        self.weight = weight
        self.seen = False
        self.var_x = self.cov = self.var_y = 0.0

    def update(self, x, y):
        if not self.seen:
            self.var_x, self.cov, self.var_y = x * x, x * y, y * y
            self.seen = True
        else:
            w = self.weight
            self.var_x += w * (x * x - self.var_x)
            self.cov += w * (x * y - self.cov)
            self.var_y += w * (y * y - self.var_y)

    def beta(self):
        if not self.seen or self.var_x == 0:
            return None
        return self.cov / self.var_x

    def corr(self):
        if not self.seen or self.var_x == 0 or self.var_y == 0:
            return None
        return self.cov / math.sqrt(self.var_x * self.var_y)

    def residual_var(self):
        r = self.corr()
        if r is None:
            return None
        return self.var_y * (1 - r * r)
