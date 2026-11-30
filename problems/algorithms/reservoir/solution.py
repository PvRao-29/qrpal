"""Reservoir sampling (Algorithm R), driven by supplied uniforms.

The first k items fill the k slots. Item i >= k (0-based, so it is the (i + 1)-th item) draws an index j
uniformly from 0..i; if j < k it overwrites slot j, which happens with probability k/(i + 1).

Why it is uniform: item i is in the reservoir right after its own step with probability k/(i + 1) (1 if i < k).
It survives a later step t with probability 1 - 1/(t + 1) = t/(t + 1), because item t evicts one particular
slot with probability 1/(t + 1). The product telescopes:

    i >= k:  k/(i + 1) * (i + 1)/(i + 2) * ... * (n - 1)/n = k/n
    i <  k:  k/(k + 1) * (k + 1)/(k + 2) * ... * (n - 1)/n = k/n

Writes after the fill: item i >= k writes with probability k/(i + 1), so by linearity the expected number is
k * (1/(k + 1) + ... + 1/n) = k (H_n - H_k), about k ln(n/k).

reservoir: time O(n), extra space O(k).  expected_replacements: O(n - k) time, O(1) space.
"""
import math


def reservoir(stream, k, uniforms):
    slots = []
    for i, item in enumerate(stream):
        if i < k:
            slots.append(item)
        else:
            j = int(uniforms[i] * (i + 1))
            if j < k:
                slots[j] = item
    return slots


def inclusion_probability(n, k, i):
    return 1.0 if n <= k else k / n


def expected_replacements(n, k):
    return k * math.fsum(1.0 / t for t in range(k + 1, n + 1))
