"""Independent oracle for Josephus.

- Simulation: an explicit list of the people, removing index (start + k - 1) mod len each time, for n <= 30000.
- Larger n, general k: the "skip a whole pass" recursion, which removes every k-th person of a full lap at once
  (floor(n / k) people) and maps the survivor of the smaller circle back. It needs O(k log n) steps rather than n,
  run with an explicit stack.
- k = 2 and huge n: the doubling recursion J(2m) = 2J(m) - 1, J(2m + 1) = 2J(m) + 1 (1-indexed), evaluated over the
  bits of n.
- kth_eliminated, larger n: an order-statistic (Fenwick) tree over the people still standing, removing the person
  at rank (r + k - 1) mod remaining each time, for m <= 3 * 10^5.
"""


def _simulate(n, k, m=None):
    people = list(range(1, n + 1))
    idx, order = 0, []
    while people:
        idx = (idx + k - 1) % len(people)
        order.append(people.pop(idx))
        if m is not None and len(order) == m:
            return order[-1]
    return order[-1]


def _skip(n, k):
    """0-indexed survivor by the lap-skipping recursion (k >= 2)."""
    stack = []
    while n > 1:
        if k > n:
            stack.append(("one", n))
            n -= 1
        else:
            stack.append(("lap", n))
            n -= n // k
    r = 0
    while stack:
        kind, size = stack.pop()
        if kind == "one":
            r = (r + k) % size
        else:
            r -= size % k
            if r < 0:
                r += size
            else:
                r += r // (k - 1)
    return r


def _doubling(n):
    bits = bin(n)[3:]          # after the leading 1
    j = 1
    for b in bits:
        j = 2 * j + 1 if b == "1" else 2 * j - 1
    return j


def survivor(n, k):
    if n <= 30000:
        return _simulate(n, k)
    if k == 1:
        return n
    if k == 2:
        return _doubling(n)
    return _skip(n, k) + 1


def kth_eliminated(n, k, m):
    if n <= 30000:
        return _simulate(n, k, m)
    size = 1
    while size < n:
        size <<= 1
    tree = [0] * (size + 1)
    for i in range(1, n + 1):                # build in O(n)
        tree[i] += 1
        j = i + (i & -i)
        if j <= size:
            tree[j] += tree[i]
    remaining, r, who = n, 0, None
    for _ in range(m):
        r = (r + k - 1) % remaining
        pos, rest, step = 0, r + 1, size     # find the (r + 1)-th person still standing
        while step:
            if pos + step <= size and tree[pos + step] < rest:
                pos += step
                rest -= tree[pos]
            step >>= 1
        who = pos + 1
        i = who
        while i <= size:
            tree[i] -= 1
            i += i & -i
        remaining -= 1
    return who


def covers(t):
    return t["call"] == "survivor" or t["args"][2] <= 3 * 10 ** 5 or t["args"][0] <= 30000


def check(ref):
    fails = []
    for n in range(1, 60):
        for k in range(1, 12):
            if ref["survivor"](n, k) != _simulate(n, k):
                fails.append(f"survivor({n}, {k}) differs from the simulation")
            if ref["kth_eliminated"](n, k, n) != ref["survivor"](n, k):
                fails.append(f"kth_eliminated(n, k, n) is not the survivor at {(n, k)}")
    for n in (10 ** 5 + 7, 3 * 10 ** 5):
        for k in (3, 10, 123):
            if ref["survivor"](n, k) != _skip(n, k) + 1:
                fails.append(f"survivor({n}, {k}) differs from the lap-skipping recursion")
    return fails
