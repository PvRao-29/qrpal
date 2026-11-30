"""Independent oracle for top-k: sort everything (no heap); the stream keeps every value it has seen and sorts on
each query."""


def top_k(values, k):
    return sorted(values, reverse=True)[:k]


class TopK:
    def __init__(self, k):
        self.k, self.seen = k, []

    def add(self, x):
        self.seen.append(x)

    def current(self):
        return sorted(self.seen, reverse=True)[:self.k]
