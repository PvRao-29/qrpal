---
title: Top of Book from Level Updates
difficulty: Medium
order: 5
minutes: 25
language: cpp
tags: order book, cache, data structures
---
Many market-data feeds do not send individual orders. They send **price-level updates** (an "L2" or
market-by-price feed): "the total bid quantity at 101.25 is now 700", "there is no longer any offer at 101.30".
The feed handler applies each update to its copy of the book, and the strategy asks the same few questions after
almost every message: what is the best bid and offer, how wide is the spread, how much is resting near the top.
Those questions sit on the critical path, so their cost is what matters.

Prices are integer ticks (see *Prices as Integer Ticks*), and on a given day an instrument trades within a band
that is known in advance: a few thousand ticks around the previous close, enforced by the exchange's price limits.
So the book can be a flat array indexed by price.

```cpp
#include <optional>
#include <utility>
#include <vector>

class L2Book {
public:
    L2Book(long long min_price, long long max_price);       // every price in the tests lies in [min_price, max_price]

    void update(char side, long long price, long long qty); // side 'B' (bid) or 'S' (ask): set the total quantity
                                                            // at that price to qty; qty == 0 removes the level
    std::optional<long long> best_bid() const;              // highest bid price with quantity; nullopt if no bids
    std::optional<long long> best_ask() const;              // lowest ask price with quantity; nullopt if no asks
    std::optional<long long> spread() const;                // best_ask() - best_bid(); nullopt if either is missing
};
```

Rules:

- An update **replaces** the quantity of a level; it does not add to it. Removing a level that is not there does
  nothing.
- "Best" means best among levels with quantity: the highest bid, the lowest ask.
- The book may be **crossed or locked** (best bid \(\ge\) best ask) for a moment: an exchange sends the two sides
  as separate messages, and a handler sees the book between them. Do not repair it; report what the levels say.
  `spread()` can then be 0 or negative.
### Example

```cpp
L2Book b(100, 200);
b.update('B', 150, 10);
b.update('B', 149, 5);
b.update('B', 145, 8);
b.update('S', 152, 7);
b.update('S', 155, 3);
b.best_bid();               // 150
b.best_ask();               // 152
b.spread();                 // 2
b.update('B', 150, 0);      // the best bid level is gone
b.best_bid();               // 149
b.update('B', 149, 0);
b.best_bid();               // 145          the scan skips the empty prices 146 to 148
b.update('S', 152, 4);      // replaces 7 by 4: an update is not an increment
b.update('B', 153, 2);      // a bid above the best ask: the book is crossed for a moment
b.spread();                 // -1
```

### Follow-up: deeper levels
A strategy rarely stops at the top: it looks at the next few levels and at how much size sits close to the touch.

```cpp
    std::optional<std::pair<long long, long long>> level(char side, int k) const;
        // the k-th best non-empty level of that side as {price, qty}, k = 0 being the best;
        // nullopt if the side has k levels or fewer
    long long depth_within(char side, long long ticks) const;
        // total quantity on that side at prices within `ticks` of that side's best price, both ends included:
        // bids at prices >= best_bid - ticks, asks at prices <= best_ask + ticks; 0 if the side is empty
```

Both count only non-empty levels and skip the empty prices in between. `std::pair<long long, long long>` (from
`<utility>`) is a two-field struct, written `{price, qty}`; the tests show it as a two-element list.

```cpp
L2Book b(100, 200);         // the same first five updates as above
b.level('B', 1);            // {149, 5}
b.level('B', 2);            // {145, 8}     the empty prices 146 to 148 are skipped
b.level('S', 2);            // std::nullopt there are only two ask levels
b.depth_within('B', 1);     // 15           bids at 149 and 150
b.depth_within('S', 3);     // 10           asks at 152 to 155
b.depth_within('S', 0);     // 7            the best level alone
```

### What to aim for
- `update`, `best_bid`, `best_ask` and `spread`: O(1) for the usual flow, in which updates happen near the top of
  the book. When the best level is removed, finding the next one may scan the array, but only as far as the next
  non-empty price.
- `level(side, k)` and `depth_within(side, ticks)`: time proportional to the stretch of prices they cover.
- One allocation, in the constructor. No `std::map` or `std::unordered_map` lookups on the hot path. A
  `std::map<long long, long long>` per side is correct and passes every test; the notes compare the two designs,
  and the Complexity view shows the difference.

### Constraints
- \(0 \le\) `max_price` \(-\) `min_price` \(\le 10^6\), prices can be negative, and every price in a test lies in
  the band. `qty` is from 0 to \(10^{12}\); `k \ge 0`; `ticks \ge 0`.
- Up to \(2 \times 10^5\) operations per test. Hidden tests run long random streams against a simple model.
- Standard library only. The tests are built with bounds checks on, so an index outside the array stops the test
  with an error.

### What the interviewer is probing
- Do you exploit the price band (an array indexed by `price - min_price`) instead of reaching for a tree?
- How do you keep the best price current when the best level disappears, and what does that cost?
- Do you handle the empty side, the crossed book and the band edges without special-case bugs?
- What does contiguous memory buy here, and when would a `std::map` be the right call after all?
