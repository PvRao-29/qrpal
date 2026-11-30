### The idea
Each side of the book is a priority queue ordered by price, then arrival. Matching only ever looks at the top
of the opposite queue. The one awkward operation is cancel, which hits an arbitrary order; make it cheap by
marking the order dead and discarding it when it surfaces.

### Derivation
- `live`: order id to `[side, price, remaining]`. An id that is not in `live` is dead (filled or cancelled).
- Two heaps of `(key, seq, id)` with key \(= \text{price}\) for asks and \(-\text{price}\) for bids, and `seq`
  an arrival counter. The top of a heap is the best price and, within it, the earliest arrival.
- `depth[side][price]`: total remaining quantity at a price, updated on rest, fill and cancel, so the size at
  the best quote is a lookup.
- `add`: repeat { drop dead entries from the opposite top; stop if it is empty or its price does not cross;
  trade the smaller remainder at the **top's** price; delete the top from `live` when it reaches zero }. Then
  push any remainder with a fresh `seq`.
- `cancel`: remove the id from `live` and reduce the depth. The heap entry stays until it reaches the top.

Every order is pushed once and popped at most once, so the cost is \(O(\log n)\) amortised per operation and
\(O(n)\) memory, dead entries included.

### Sanity checks
- After any `add`, best bid \(<\) best ask whenever both exist. Otherwise matching stopped too early.
- The fills of one incoming buy come at non-decreasing prices, all at or below its limit.
- A partly filled resting order is still at the top with its old `seq`, so it keeps priority for free.
- Total filled quantity for any order never exceeds its size.

### Usual mistakes
- Trading at the incoming order's limit instead of the resting order's price.
- Sending a partly filled resting order to the back of its queue.
- `cancel` returning `True` for an order that was already filled, or leaving its size in the level total.
- Scanning or sorting the whole book on every operation: fine on ten orders, quadratic on a real stream.

### Follow-ups an interviewer asks next
- **What instead of lazy deletion?** A sorted map from price to a FIFO list plus an id-to-node map gives
  \(O(1)\) cancels and no dead entries. If prices live on a bounded tick grid, an array indexed by price is faster still.
- **Why price-time priority?** It rewards whoever improves the price, then whoever commits first, which
  tightens spreads. Pro-rata matching rewards size instead and invites over-quoting.
- **What is queue position worth?** The front of the queue is filled by small, mostly uninformed orders. The
  back is filled only when the whole level is swept, just before the price moves through it. Same price,
  worse adverse selection.
- **How would you add market or immediate-or-cancel orders?** The same loop, with no price limit, or with the
  remainder dropped instead of rested.
