### The idea
A price is a small integer in a known band, so it can index an array directly. That turns the book into two
arrays of quantities, `qty[price - min_price]`, plus one remembered index per side: where the best level is.
An update writes one slot. A query reads one or two numbers. The only real work happens when the best level is
removed, and then the next level is almost always a tick or two away, because real books are dense near the top.

### Derivation
Per side keep `qty[]` and `best` (\(-1\) when the side is empty). Write \(d = +1\) for bids (higher is better)
and \(d = -1\) for asks.

- `update(side, p, q)` with \(q > 0\): `qty[i] = q`; if the side is empty or \(i\) is better than `best`,
  `best = i`.
- `update(side, p, 0)`: `qty[i] = 0`; if \(i\) was the best, scan \(i - d, i - 2d, \dots\) for the first
  non-zero slot (or fall off the band: the side is now empty).
- `best_bid`, `best_ask`, `spread`: read `best`. No search at all.
- `level(side, k)`: start at `best` and hop to the next non-zero slot \(k\) times.
- `depth_within(side, t)`: add `qty[best]`, `qty[best - d]`, ..., `qty[best - t d]`, stopping at the band edge.

With one struct per side and \(d\) stored in it, the two sides share every line of code: the classic source of
bugs here is a hand-copied ask side with one comparison left the wrong way round.

### Sanity checks
- After any sequence of updates, `best` is the extreme non-zero index: the invariant every operation must keep.
- The scan cost after a removal is the gap to the next level, in ticks. Near the touch of a liquid instrument it
  is 1 or 2.
- Memory: a band of \(10^6\) ticks is 8 MB per side. A band of a few thousand ticks is tens of KB and sits in cache.
- In the Complexity view on this machine, the array is about 4 times faster than `std::map` at 64,000 levels and
  hundreds of times faster than an unsorted vector, which is quadratic.

### Usual mistakes
- Adding to a level instead of replacing it. A market-by-price feed sends totals.
- Leaving `best` pointing at a level that has just been emptied.
- Scanning in the wrong direction, or past the end of the array, after the best level goes.
- Counting empty prices in `level(k)`, or levels instead of ticks in `depth_within`.
- "Fixing" a crossed book. The next message usually uncrosses it; the handler's job is to mirror the feed.
- A `std::map<double, long long>`: two keys for one price, and a tree walk for every lookup.

### Why not a std::map?
A `std::map` is a red-black tree: one heap node per level, \(\log n\) pointer hops per lookup, each hop a likely
cache miss, and an allocation for every new level. The array does one indexed load. The map is still the right
tool when the band is unknown or enormous (a feed carrying every option strike), or when the levels are sparse
across a wide range; a hybrid keeps an array window around the touch and a map for the far levels.

### Follow-ups an interviewer asks next
- The best level empties and the next one is 10,000 ticks away? (Keep a bitmap of non-empty levels and jump a
  64-bit word at a time with `countr_zero`, as in *Bit Tricks*; or a second-level summary bitmap.)
- The price leaves the band? (Re-centre: copy the live window into a new array off the hot path, or use a ring of
  levels indexed by `price mod N` around the touch.)
- The VWAP to buy \(Q\) units now? (Walk the ask levels from the best, taking \(\min(\text{qty}, \text{remaining})\)
  at each.)
- Many instruments at once? (One small book each, in one contiguous array of books, indexed by instrument id.)
