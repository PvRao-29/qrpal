"""Hierarchical risk parity: single-linkage clustering on correlation distance, quasi-diagonal order, recursive
bisection with inverse-variance cluster weights.

1. Distance d_ij = sqrt((1 - rho_ij) / 2), rho_ij = S_ij / sqrt(S_ii S_jj).
2. Single linkage, agglomerative. Start with singletons labelled 0..n-1; a cluster's label is its smallest
   asset index. The distance between clusters is the smallest distance between their members. Repeatedly merge
   the pair at the smallest distance, ties broken by the smaller (label_a, label_b) with label_a < label_b. The
   merged cluster lists the members of the cluster labelled label_a first, then those of label_b. Cluster
   distances are kept in a matrix and updated after each merge by d(k, a u b) = min(d(k, a), d(k, b))
   (the Lance-Williams update for single linkage). O(n^3) overall (O(n^2) per merge to find the minimum).
3. The order of the last cluster is the quasi-diagonal order: correlated assets end up next to each other.
4. Recursive bisection on the ordered list: split a list of length m >= 2 into its first m // 2 entries and the
   rest. Each half's variance is that of its inverse-variance portfolio (w_i proportional to 1/S_ii inside the
   half). The first half receives the fraction 1 - V1 / (V1 + V2) of the parent's weight, the second the rest.
   Every asset's weight is the product of the fractions along its path. O(n^2 log n).
"""
import math


def single_linkage(cov):
    n = len(cov)
    s = [math.sqrt(cov[i][i]) for i in range(n)]
    D = [[math.sqrt(max((1 - cov[i][j] / (s[i] * s[j])) / 2, 0.0)) for j in range(n)] for i in range(n)]
    members = {i: [i] for i in range(n)}
    merges = []
    while len(members) > 1:
        labels = sorted(members)
        best = None
        for x in range(len(labels)):
            for y in range(x + 1, len(labels)):
                a, b = labels[x], labels[y]
                key = (D[a][b], a, b)
                if best is None or key < best:
                    best = key
        d, a, b = best
        merges.append([a, b, d])
        members[a] = members[a] + members.pop(b)
        for k in members:
            if k != a:
                D[a][k] = D[k][a] = min(D[a][k], D[b][k])
    return merges, members[min(members)]


def hrp_order(cov):
    return single_linkage(cov)[1]


def hierarchical_merges(cov):
    return single_linkage(cov)[0]


def _cluster_var(cov, idx):
    inv = [1 / cov[i][i] for i in idx]
    t = sum(inv)
    w = [v / t for v in inv]
    return sum(w[a] * cov[i][j] * w[b] for a, i in enumerate(idx) for b, j in enumerate(idx))


def hrp_weights(cov):
    n = len(cov)
    w = [1.0] * n

    def split(items):
        if len(items) < 2:
            return
        h = len(items) // 2
        left, right = items[:h], items[h:]
        v1, v2 = _cluster_var(cov, left), _cluster_var(cov, right)
        alpha = 1 - v1 / (v1 + v2)
        for i in left:
            w[i] *= alpha
        for i in right:
            w[i] *= 1 - alpha
        split(left)
        split(right)

    split(hrp_order(cov))
    return w
