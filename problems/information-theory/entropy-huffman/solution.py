"""Entropy and Huffman codes.

Entropy in bits: H = -sum p_i log2 p_i over the symbols with p_i = c_i / T > 0 (0 log 0 = 0). When one count is
almost the whole total, p is a double just below 1 and log(p) of it has an absolute error of about 1e-16, which is
large next to an entropy of 1e-11. So for a dominant symbol (c > T/2) take log p = log1p(-(T - c)/T), where T - c is
an exact integer.

Huffman: repeatedly merge the two lightest nodes; each merge adds one bit to every symbol below it. With a heap
keyed by (weight, label), where a node's label is the smallest symbol index inside it, the tie rule of the
statement is the heap order. Lengths come from a depth-first walk of the finished tree. The expected length is
sum p_i l_i; it equals the sum of the weights of all merged nodes divided by T, whatever the tie rule.

Block coding (follow-up): the k-th extension of an iid source has weights c_{i1} c_{i2} ... c_{ik} (exact
integers); Huffman on them gives L_k with H <= L_k / k < H + 1/k.

Time O(n log n) for n symbols (O(m^k log m^k) for blocks); space O(n).
"""
import heapq
import itertools
import math


def entropy_bits(counts):
    total = sum(counts)
    terms = []
    for c in counts:
        if c <= 0:
            continue
        p = c / total
        if 2 * c > total:
            lp = math.log1p(-(total - c) / total)
        else:
            lp = math.log(c / total)
        terms.append(-p * lp)
    return math.fsum(terms) / math.log(2)


def _huffman_tree(weights):
    """Children lists of the Huffman tree over the positive weights; returns (children, root, leaves)."""
    heap = [(w, i, i) for i, w in enumerate(weights) if w > 0]      # (weight, label, node id)
    heapq.heapify(heap)
    children = {}
    nxt = len(weights)
    root = heap[0][2] if len(heap) == 1 else None
    while len(heap) > 1:
        w1, l1, a = heapq.heappop(heap)
        w2, l2, b = heapq.heappop(heap)
        children[nxt] = (a, b)
        heapq.heappush(heap, (w1 + w2, min(l1, l2), nxt))
        root = nxt
        nxt += 1
    return children, root


def huffman_lengths(counts):
    children, root = _huffman_tree(counts)
    out = [0] * len(counts)
    stack = [(root, 0)]
    while stack:
        node, d = stack.pop()
        if node in children:
            a, b = children[node]
            stack.append((a, d + 1))
            stack.append((b, d + 1))
        else:
            out[node] = d
    return out


def huffman_expected_length(counts):
    total = sum(counts)
    lengths = huffman_lengths(counts)
    return sum(c * l for c, l in zip(counts, lengths)) / total


def block_huffman_rate(counts, k):
    blocks = [math.prod(t) for t in itertools.product(counts, repeat=k)]
    blocks = [w for w in blocks if w > 0]
    total = sum(blocks)
    lengths = huffman_lengths(blocks)
    return sum(w * l for w, l in zip(blocks, lengths)) / total / k
