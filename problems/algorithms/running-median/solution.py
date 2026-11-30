"""Running median with two heaps.

Split the values seen so far into a lower half and an upper half:

    low   a max-heap (stored negated) holding the smaller half
    high  a min-heap holding the larger half

with every value in low <= every value in high, and len(low) == len(high) or len(high) + 1. Then the median is
the top of low (odd count) or the mean of the two tops (even count). A new value goes to the side it belongs
on by comparing with the top of low; if that breaks the size rule, move one top across.

add: O(log n).  median: O(1).  Space O(n) (an exact median of a stream cannot be kept in less).
"""
import heapq


class MedianStream:
    def __init__(self):
        self.low = []       # negated values: -low[0] is the largest of the lower half
        self.high = []

    def add(self, x):
        if self.low and x > -self.low[0]:
            heapq.heappush(self.high, x)
        else:
            heapq.heappush(self.low, -x)
        if len(self.low) > len(self.high) + 1:
            heapq.heappush(self.high, -heapq.heappop(self.low))
        elif len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def median(self):
        if not self.low:
            return None
        if len(self.low) > len(self.high):
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2
