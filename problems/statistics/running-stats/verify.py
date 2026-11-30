"""Independent oracle for Running Mean and Variance: a model that keeps the count, sum and sum of squares as exact
fractions. That is the "textbook formula" the statement warns about, (sum x^2 - (sum x)^2 / n) / (n - 1), which
cancels catastrophically in double precision but is exact here. (tests.py separately pins every answer from a
replay on a plain list, with deviations from the mean.)"""
from fractions import Fraction as F


class RunningStats:
    def __init__(self):
        self.n, self.s, self.q = 0, F(0), F(0)

    def add(self, x):
        self.n, self.s, self.q = self.n + 1, self.s + F(x), self.q + F(x) ** 2

    def remove(self, x):
        self.n, self.s, self.q = self.n - 1, self.s - F(x), self.q - F(x) ** 2

    def mean(self):
        return float(self.s / self.n) if self.n else None

    def variance(self):
        if self.n < 2:
            return None
        return float((self.q - self.s * self.s / self.n) / (self.n - 1))
