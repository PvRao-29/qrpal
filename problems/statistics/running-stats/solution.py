"""Running mean and variance with removal (Welford's update and its inverse).

State: n, the mean m, and S = sum of squared deviations from the current mean.

add(x):      d = x - m_old;   m_new = m_old + d / n_new;        S_new = S_old + d * (x - m_new)
remove(x):   d = x - m_old;   m_new = m_old - d / (n_old - 1);  S_new = S_old - d * (x - m_new)

Both follow from  S_n - S_(n-1) = (x - mean_(n-1)) * (x - mean_n). Every quantity that is stored or
subtracted is a deviation from the mean, so a large common offset in the data never enters a
cancellation. The textbook form (sum x^2 - (sum x)^2 / n) / (n - 1) subtracts two numbers of size
n * offset^2 and loses everything once offset^2 / variance approaches 1e16.

variance() = S / (n - 1), the unbiased sample variance.

Time O(1) per operation, space O(1).
"""


class RunningStats:
    def __init__(self):
        self.n = 0
        self.m = 0.0
        self.s = 0.0

    def add(self, x):
        self.n += 1
        d = x - self.m
        self.m += d / self.n
        self.s += d * (x - self.m)

    def remove(self, x):
        self.n -= 1
        if self.n == 0:
            self.m, self.s = 0.0, 0.0
            return
        d = x - self.m
        self.m -= d / self.n
        self.s -= d * (x - self.m)
        if self.n == 1 or self.s < 0:
            self.s = 0.0

    def mean(self):
        return self.m if self.n else None

    def variance(self):
        return self.s / (self.n - 1) if self.n >= 2 else None
