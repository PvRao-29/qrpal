"""K-way merge with a heap.

At any moment the next event overall is the earliest of the k feeds' current heads. Keep those heads in a
min-heap keyed by (timestamp, feed index, position): pop the smallest, emit it, and push the same feed's next
event. The key makes ties come out by feed index, then by position, with no extra work.

The heap never holds more than k entries, so each of the N events costs O(log k).

Dedupe: the merged order already puts the first event at each timestamp first, so keep an event only when its
timestamp differs from the last one kept.

Time O(N log k), extra space O(k) beyond the output.
"""
import heapq


def _merged(feeds):
    heap = [(feed[0][0], i, 0) for i, feed in enumerate(feeds) if feed]
    heapq.heapify(heap)
    while heap:
        _, i, pos = heap[0]
        feed = feeds[i]
        yield feed[pos]
        pos += 1
        if pos < len(feed):
            heapq.heapreplace(heap, (feed[pos][0], i, pos))
        else:
            heapq.heappop(heap)


def merge_feeds(feeds):
    return list(_merged(feeds))


def merge_dedupe(feeds):
    out = []
    for event in _merged(feeds):
        if not out or event[0] != out[-1][0]:
            out.append(event)
    return out
