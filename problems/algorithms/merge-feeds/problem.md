---
title: Merging Feeds
difficulty: Medium
order: 9
minutes: 20
tags: heaps, merging, streams
refs: Bester, Interview Primer, question 26 (merge sort and merging two sorted vectors); Max Dama on Automated Trading, §5.1 (Data: quote and trade records)
---
The same instrument trades on many venues, and each venue sends its own feed, already in time order. A backtest
needs one consolidated tape: every event from every feed, in time order, with a fixed rule for simultaneous
events so that the replay is reproducible.

`feeds` is a list of \(k\) lists. Each feed is a list of `[timestamp, value]` pairs sorted by timestamp
(non-decreasing; timestamps can repeat within a feed and across feeds).

```
merge_feeds(feeds: list) -> list
```

Return a single list of all the `[timestamp, value]` pairs, ordered by timestamp. **Ties**: events with equal
timestamps come in order of feed index (position in `feeds`), and events from the same feed keep their original
order. With \(N\) events in total, aim for \(O(N \log k)\).

### Example
```
feeds = [
    [[1, 10.0], [4, 10.2], [4, 10.3]],
    [[2, 20.0], [4, 20.5]],
    [],
    [[0, 30.0], [9, 30.1]],
]
merge_feeds(feeds)
    -> [[0, 30.0], [1, 10.0], [2, 20.0], [4, 10.2], [4, 10.3], [4, 20.5], [9, 30.1]]
```

### Follow-up: one event per timestamp
Downstream code wants at most one event per timestamp. Do the same merge but keep only the **first** event at
each timestamp (first in the merged order above) and drop the rest.

```
merge_dedupe(feeds: list) -> list
```

```
merge_dedupe(feeds) -> [[0, 30.0], [1, 10.0], [2, 20.0], [4, 10.2], [9, 30.1]]
```

### Constraints
- Timestamps are non-negative integers; values are floats (checked to a relative tolerance of \(10^{-9}\)).
- Up to 10,000 feeds and about 150,000 events in one test. Looking at the head of every feed to choose each next
  event is \(O(Nk)\) and will not finish.
- Feeds may be empty; `feeds` itself may be empty.

### What the interviewer is probing
- Do you see that only the \(k\) current heads compete, and that a heap picks the winner in \(O(\log k)\)?
- Do you build the tie rule into the heap key instead of patching the order afterwards?
- Can you compare honestly with "concatenate and sort", and say when each is the right tool?
