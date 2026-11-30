"""Sliding median with two heaps and lazy deletion.

Split the window at sorted index k: `small` is a max-heap holding its k + 1 smallest entries, `large` a
min-heap holding the rest. The answer is then the top of `small` (and the top of `large` for the upper middle
of an even window). Entries are (value, index) pairs, so equal values are still totally ordered.

A heap cannot delete from its middle, so an entry that leaves the window is not removed. It is only *counted*
as gone, on the side it lives in (compare it with the top of `small` to find out which), and it is physically
popped when it reaches the top of its heap. Because an entry's index says whether it is still in the window,
no separate "to delete" table is needed.

Per step: push the new entry, account for the one leaving, pop dead tops, move one live top across if `small`
does not hold exactly k + 1 live entries, pop dead tops again. Each is O(log(heap size)).

Dead entries buried deep would let the heaps grow with n (try a rising series), so both heaps are rebuilt from
their live entries whenever they hold more than about two windows' worth. That costs O(window) at most once
per `window` steps, so it is O(1) amortised.

Time O(n log window), extra space O(window).
"""
import heapq


def _sliding_order_stat(xs, window, k, also_next=False):
    """For each full window: the element at sorted index k, or [that, the element at index k + 1]."""
    out = []
    small, large = [], []           # small holds (-value, -index): a max-heap; large holds (value, index)
    n_small = 0                     # live entries in small
    push, pop = heapq.heappush, heapq.heappop
    for i, x in enumerate(xs):
        dead = i - window           # indices <= dead are out of the window
        # 1. the new entry goes to the side it belongs on
        if small and (x, i) > (-small[0][0], -small[0][1]):
            push(large, (x, i))
        else:
            push(small, (-x, -i))
            n_small += 1
        # 2. the entry leaving the window is only counted out
        if dead >= 0 and (xs[dead], dead) <= (-small[0][0], -small[0][1]):
            n_small -= 1
        # 3. dead entries are popped when they surface
        while small and -small[0][1] <= dead:
            pop(small)
        while large and large[0][1] <= dead:
            pop(large)
        # 4. restore the split: small must hold k + 1 live entries (fewer while the window fills)
        target = min(k + 1, i + 1)
        if n_small > target:
            v, j = pop(small)
            push(large, (-v, -j))
            n_small -= 1
            while small and -small[0][1] <= dead:
                pop(small)
        elif n_small < target:
            v, j = pop(large)
            push(small, (-v, -j))
            n_small += 1
            while large and large[0][1] <= dead:
                pop(large)
        # 5. keep the heaps from filling up with dead entries
        if len(small) + len(large) > 2 * window + 32:
            small = [e for e in small if -e[1] > dead]
            large = [e for e in large if e[1] > dead]
            heapq.heapify(small)
            heapq.heapify(large)
        if i >= window - 1:
            out.append([-small[0][0], large[0][0]] if also_next else -small[0][0])
    return out


def sliding_median(xs, window):
    if window % 2:
        return [float(v) for v in _sliding_order_stat(xs, window, window // 2)]
    return [(a + b) / 2 for a, b in _sliding_order_stat(xs, window, window // 2 - 1, also_next=True)]


def sliding_quantile(xs, window, q):
    return _sliding_order_stat(xs, window, int(q * (window - 1)))
