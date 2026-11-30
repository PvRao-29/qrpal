### The idea
The next event of the merged tape is always the earliest among the feeds' *current first unread events*. There
are only \(k\) of those. Keep them in a min-heap: taking the smallest and replacing it with the next event of the
same feed costs \(O(\log k)\), and nothing else in any feed needs to be looked at.

### Derivation
1. Push `(timestamp, feed_index, position)` for the first event of every non-empty feed; heapify. \(O(k)\).
2. Repeatedly take the smallest entry, emit that event, and replace it with the next event of the same feed
   (`heapq.heapreplace`), or pop it if the feed is exhausted.

Tuples compare field by field, so equal timestamps are ordered by feed index automatically. Only one event per
feed is ever in the heap, so events of one feed leave in their original order. The heap never holds more than
\(k\) entries: \(O(N \log k)\) time, \(O(k)\) extra space.

**Dedupe.** The merged order already lists the "first" event at each timestamp first. Remember the last timestamp
you emitted and skip events that repeat it: \(O(1)\) extra work per event.

### Sanity checks
- \(k = 1\): the heap has one entry and the feed comes out unchanged.
- \(k = 2\) is the merge step of merge sort; the heap generalises it to \(k\) inputs.
- If every event has the same timestamp, the output is feed 0 in order, then feed 1, and so on, and the deduped
  output is a single event.

### Usual mistakes
- Putting the value in the heap key, as in `(timestamp, value, ...)`: ties are then broken by price, not by feed.
- Pushing the events themselves, `[timestamp, value]`, with no feed index: same problem, and equal events from
  different feeds become indistinguishable.
- Scanning all \(k\) heads for the minimum at every step: \(O(Nk)\). With 10,000 feeds that is 10,000 comparisons
  per event.
- Merging the feeds one after another into a growing result: the early feeds are copied \(k\) times, \(O(Nk)\)
  again. Merging in pairs like a tournament is fine and is also \(O(N \log k)\).
- Deduplicating with a list membership test (`if t not in seen_list`), which is quadratic.

### The honest comparison with sorting
`sorted(all_events, key=timestamp)` is a correct answer here: Python's sort is stable, so concatenating the feeds
in order and sorting by timestamp alone reproduces the tie rule. It is also *fast*. Timsort detects the \(k\)
sorted runs and merges them, so it does about \(N \log k\) comparisons in C, and on this problem's tests it beats
the pure-Python heap by a wide margin. The heap earns its place when the feeds are **streams**: it needs only the
next event of each feed, uses \(O(k)\) memory, and produces output as it goes (`heapq.merge` is this algorithm as
a lazy iterator). A live consolidated feed, or files too large to load, cannot be sorted in one piece.

### Follow-ups an interviewer asks next
- *Feeds have different latencies. What does "time order" mean?* Order by exchange timestamp for research, by
  receive timestamp to replay what a strategy could have seen; never mix the two.
- *A feed delivers late or out of order?* Buffer each feed for a bounded delay (a watermark) and merge only events
  older than the watermark.
- *Merge \(k\) sorted files that do not fit in memory?* The same heap over file iterators: an external merge sort.
- *Dedupe by value rather than by timestamp (the same trade reported by two venues)?* Hash a trade key and keep a
  set of recent keys with a time-based expiry.
