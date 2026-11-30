"""Independent oracle for running-median: a sorted list maintained with bisect.insort (no heaps); the median read
from the middle of it, averaged exactly for an even count."""
from bisect import insort
from fractions import Fraction as F


class MedianStream:
    def __init__(self):
        self.xs = []

    def add(self, x):
        insort(self.xs, x)

    def median(self):
        n = len(self.xs)
        if n == 0:
            return None
        if n % 2:
            return float(self.xs[n // 2])
        return float((F(self.xs[n // 2 - 1]) + F(self.xs[n // 2])) / 2)
