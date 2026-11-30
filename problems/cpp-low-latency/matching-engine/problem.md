---
title: Matching Engine
difficulty: Hard
order: 10
minutes: 45
language: cpp
tags: order book, matching engine, data structures
---
An exchange's matching engine, and every simulator that replays one for backtesting, is a limit order book
that sees millions of messages a day and has to answer each one in a bounded, small amount of time. Most of
those messages are not trades: they are new orders and cancels close to the best prices. The design question is
how to make *that* flow O(1), and where to keep the memory so that nothing is allocated while the market is busy.

Build the book for one instrument. Prices are whole ticks inside a known band `[min_price, max_price]`; every
order is a limit order, matched by **price-time priority**:

1. **Match.** An incoming buy trades with resting sells priced at or below its limit; an incoming sell with
   resting buys priced at or above its limit. While the incoming order has quantity left and such an order
   exists, trade with the best one: the lowest ask for a buy, the highest bid for a sell, and within one price
   the **oldest**. Each trade is for the smaller of the two remaining quantities and happens **at the resting
   order's price**.
2. **Rest.** Whatever is left of the incoming order joins the book at its limit price, behind every order
   already resting there. A resting order that is partly filled keeps its place in the queue.

```cpp
#include <cstddef>
#include <optional>
#include <unordered_map>
#include <utility>
#include <vector>

struct Fill {
    long long resting_id;   // the order that was resting in the book
    long long price;        // the resting order's price, in ticks
    long long qty;
};

class MatchingEngine {
public:
    MatchingEngine(long long min_price, long long max_price, std::size_t max_orders);

    std::vector<Fill> limit(long long id, char side, long long price, long long qty);  // side 'B' or 'S'
    bool cancel(long long id);
    std::optional<std::pair<long long, long long>> best_bid() const;   // [price, total qty at that price]
    std::optional<std::pair<long long, long long>> best_ask() const;
    std::optional<long long> order_qty(long long id) const;           // remaining qty of a resting order
};
```

- **`limit`** matches, rests the remainder, and returns the fills in the order they happened (an empty vector if
  there were none). The tests show a `Fill` as `[resting_id, price, qty]`.
- **`cancel`** removes a resting order and returns `true`; it returns `false` and changes nothing if the id is not
  resting (never seen, already filled, already cancelled).
- **`best_bid` / `best_ask`** return the best price on that side and the total quantity resting there, or
  `std::nullopt` (shown as `null`) if that side is empty.
- **`order_qty`** returns how much of a resting order is left, or `std::nullopt` if it is not resting.

### Example

```cpp
MatchingEngine e(90, 110, 100);   // prices 90..110, at most 100 orders resting at once
e.limit(1, 'S', 101, 5);   // []
e.limit(2, 'S', 101, 3);   // []        queues behind order 1 at 101
e.limit(3, 'S', 103, 4);   // []
e.limit(4, 'B', 99, 6);    // []        does not cross: rests
e.best_ask();              // [101, 8]
e.limit(5, 'B', 102, 7);   // [[1, 101, 5], [2, 101, 2]]   at 101, not 102; oldest first; nothing left to rest
e.order_qty(2);            // 1         partly filled, still first in line
e.cancel(2);               // true
e.best_ask();              // [103, 4]  the 101 level emptied, so the best ask moved up
e.order_qty(5);            // null      fully filled on arrival: it never rested
```

### What "fast" means here
Most activity is near the best prices, and the benchmark is built that way. Aim for O(1) per operation in that
flow:

- **Price levels in a flat array** indexed by `price - min_price`, one per tick of the band, per side. No tree, no
  hashing on price.
- **A FIFO queue per level that can drop an order from the middle in O(1)**: a doubly linked list whose links are
  indices stored inside the order records (an *intrusive* list), not a `std::list`, which allocates a node per
  element.
- **An id → order map** for `cancel` (a `std::unordered_map`, reserved up front, is fine).
- **The best bid and ask tracked as indices.** Resting an order can only improve the best. When the best level
  empties, walk outward to the next non-empty level.
- **No allocation on the hot path.** At most `max_orders` orders rest at once in any test, so the order records
  can live in one pool sized in the constructor, with a free list of slots to reuse.

A book built on `std::map<long long, std::deque<...>>` per side is also correct and also passes; the notes compare
the two.

### Follow-up: IOC, FOK and modify

```cpp
    std::vector<Fill> ioc(long long id, char side, long long price, long long qty);
    std::vector<Fill> fok(long long id, char side, long long price, long long qty);
    std::optional<std::vector<Fill>> modify(long long id, long long new_price, long long new_qty);
```

- **`ioc`** (immediate or cancel) matches exactly like `limit`, then drops the remainder instead of resting it.
- **`fok`** (fill or kill): if the resting quantity on the other side at prices that cross the limit is at least
  `qty`, execute it in full like `ioc`; otherwise do nothing at all and return `[]`. Never a partial fill.
- **`modify`** changes a resting order's price and remaining quantity (`new_qty >= 1` is the new *open* quantity).
  It returns `std::nullopt` if the id is not resting. If the price is unchanged and `new_qty` is not more than what
  is left, the order shrinks in place, **keeps its queue position**, and the result is `[]`. Anything else (a new
  price, or more quantity) **loses priority**: it is exactly a `cancel(id)` followed by
  `limit(id, same side, new_price, new_qty)`, which may trade; return that call's fills.

```cpp
// continuing the example
e.modify(4, 99, 2);        // []                 smaller, same price: keeps its place
e.ioc(6, 'S', 99, 5);      // [[4, 99, 2]]       the other 3 are dropped, nothing rests
e.fok(7, 'B', 103, 5);     // []                 only 4 available at or below 103
e.fok(8, 'B', 103, 4);     // [[3, 103, 4]]
e.modify(3, 103, 1);       // null               order 3 was just filled
```

### Constraints
- \(-10^9 \le\) `min_price` \(\le\) `max_price` \(\le 10^9\), with at most \(10^6\) ticks in the band. Every price
  in a call lies in the band. Quantities are \(\ge 1\) and fit comfortably in a `long long`.
- Order ids are positive, unique across `limit`, `ioc` and `fok`, and never reused (a `modify` keeps its id).
  There are no market orders and no self-trade checks.
- At most `max_orders` \(\le 10^6\) orders rest at once; up to \(5 \times 10^5\) operations per test. The hidden
  tests are long random streams (near the touch, spread over a wide band, on a one-tick band) and every return
  value must match exactly.

### What the interviewer is probing
- The rules, exactly: who trades first, at whose price, what happens to a remainder, and which modifications
  keep queue priority.
- A data structure whose cost matches the flow: array-indexed levels, an intrusive FIFO with O(1) removal from
  the middle, and an id index, all allocated before the first order arrives.
- The invariants you can state: the book is never crossed after a call returns, a level's total equals the sum of
  its orders, and a cancelled or filled order never trades again.
- What the worst case is (the best level empties and the next one is far away) and what you would do about it.
