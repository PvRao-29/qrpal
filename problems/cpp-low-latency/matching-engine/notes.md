### The idea
Every message asks three questions: what is the best price, who is first in line there, and where is order X.
Answer each with an index, not a search: levels in an array indexed by `price - min_price`, each level's queue a
doubly linked list threaded through the order records, an id map to the record. All of it is allocated in the
constructor, so the hot path only moves indices around.

### Derivation
`Level {head, tail, total}` per tick and side; `Node {id, qty, level, prev, next, side}` in one pool with a free
list; `where[id] -> node`; `best_bid` = highest non-empty bid index, `best_ask` = lowest non-empty ask index.

- **Rest**: append at `tail`, add to `total`, then `best_bid = max(best_bid, i)` (asks: `min`). Resting can only
  improve the best.
- **Match**: while quantity is left and the opposite best crosses, trade with that level's `head` at **the
  level's** price, for `min(left, head.qty)`. A partial fill leaves the head where it is.
- **Remove** (cancel, or a resting order filled to zero): relink `prev` and `next`, subtract from `total`, free
  the slot. If the level emptied and it was the best, walk outward to the next non-empty level.
- **FOK**: sum the crossing levels' totals first, stopping once you reach `qty`; trade only if it is enough.
- **Modify**: same price and no more quantity: change `qty` and `total` in place. Anything else: remove, then
  `limit`. Priority is only lost when the order asks for more than it had.

Everything is O(1) except the walk after the best level empties, which is O(empty ticks skipped): one or two
near the touch, the whole band in the worst case.

### Array or `std::map`?
A `std::map<price, queue>` costs O(log L) per new level, allocates a node per level and chases pointers, but
takes any price and its next level is one step away. The array is O(1) and cache-friendly but needs a bounded
band, O(band) memory, and the walk. Bound the walk with a bitmap of non-empty levels, scanned 64 ticks at a time
with `std::countr_zero` (the bit-tricks follow-up).

### Sanity checks
- After every call the book is not crossed: `best_bid < best_ask` whenever both exist.
- A level's `total` equals the sum of its orders; a buy's fills come at non-decreasing prices, all at or below its limit.
- An FOK fills exactly `qty` or nothing; `modify(id, same price, same qty)` changes nothing.
- On the benchmark the reference's time per op creeps up about 1.5x from the smallest size to the largest, so
  the fit may say O(n log n). That is the cache, not the algorithm: random cancels touch more memory as the book
  grows. A naive version's time per op grows with n itself: 16 times over a 32-fold range.

### Usual mistakes
- Filling at the incoming order's price; sending a partly filled order to the back.
- Getting modify backwards (a reduction losing priority, an increase keeping it); an FOK that counts only the
  best level; an IOC that rests.
- Not moving the best when its level empties, or a cancel that leaves its quantity in `total`.
- `std::list` per level (one allocation per order) or `vector::erase` from the middle of a queue (O(depth)).
- Holding `Node& o = pool[k]` across a `push_back` on the pool: the vector may reallocate, and `o` now dangles.

### Follow-ups an interviewer asks next
- **Market orders?** An IOC with the band edge as its limit.
- **Return fills without allocating?** Write them into a preallocated buffer, or call a callback per fill.
- **What still allocates?** `std::unordered_map` allocates a node per insert; use a flat open-addressing table.
- **Queue position of an order?** Walk from the head, O(position).
