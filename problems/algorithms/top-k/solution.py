"""The k largest values with a min-heap of size k.

Keep the best k seen so far in a min-heap, so the weakest of them is at the top. A new value only matters if it
beats that weakest one, in which case it replaces it (one O(log k) sift). At the end the heap holds the k
largest; sort them for output.

    top_k:  time O(n log k), extra space O(k)   (a full sort is O(n log n) time and O(n) space)
    TopK:   add is O(log k), current is O(k log k); memory stays O(k) however long the stream runs
"""
import heapq
from itertools import islice


def top_k(values, k):
    if k <= 0:
        return []
    it = iter(values)
    heap = list(islice(it, k))                  # the first k values (fewer if the input is short)
    heapq.heapify(heap)
    for x in it:
        if x > heap[0]:
            heapq.heapreplace(heap, x)
    heap.sort(reverse=True)
    return heap


class TopK:
    def __init__(self, k):
        self.k = k
        self.heap = []

    def add(self, x):
        if len(self.heap) < self.k:
            heapq.heappush(self.heap, x)
        elif self.k > 0 and x > self.heap[0]:
            heapq.heapreplace(self.heap, x)

    def current(self):
        return sorted(self.heap, reverse=True)
