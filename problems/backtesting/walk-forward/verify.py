"""Independent oracle for walk-forward: the definitions, literally.

- walk_forward: the number of full test blocks is (n - train) // test; block j starts at train + j * test;
- purged_kfold: assign every observation to its fold by cumulative block sizes; a training candidate j is purged if
  its label window [j, j + h] intersects the window [i, i + h] of any test observation i (checked pairwise); the
  embargo removes the `embargo` indices after the last index removed on the right (or after the block).
"""


def walk_forward(n, train, test, anchored):
    if n - train < test:
        return []
    return [[0 if anchored else train + j * test - train, train + j * test, train + j * test, train + (j + 1) * test]
            for j in range((n - train) // test)]


def purged_kfold(n, k, horizon, embargo):
    sizes = [n // k + (1 if f < n % k else 0) for f in range(k)]
    fold_of, f, filled = [], 0, 0
    for i in range(n):
        while filled == sizes[f]:
            f, filled = f + 1, 0
        fold_of.append(f)
        filled += 1
    out = []
    for f in range(k):
        test = [i for i in range(n) if fold_of[i] == f]
        a, b = test[0], test[-1] + 1
        removed = set(test)
        for j in range(n):
            if j not in removed and any(max(i, j) <= min(i, j) + horizon for i in test):
                removed.add(j)
        right = [j for j in removed if j >= b]
        last = max(right) if right else b - 1
        removed |= set(range(last + 1, min(n, last + 1 + embargo)))
        out.append([a, b, [j for j in range(n) if j not in removed]])
    return out


def covers(t):
    return t["call"] == "walk_forward" or t["args"][0] <= 3000
