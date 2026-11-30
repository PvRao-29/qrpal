---
title: Limit Order Book
difficulty: Hard
order: 12
minutes: 30
tags: order book, matching engine, heaps
refs: Max Dama on Automated Trading, §5.1 (Data: quote, trade and order-book data), §7.1 (Liquidity Impact: spread and depth) and §8.2 (Common Specialized Patterns: the finite state machine for working orders)
---
Build the matching engine for one instrument. Every order is a limit order, and the book matches them by
**price-time priority**: the best price trades first, and among orders at the same price the one that arrived
first trades first.

```
class OrderBook:
    def add(self, order_id: int, side: str, price: int, qty: int) -> list
    def cancel(self, order_id: int) -> bool
    def best_bid(self) -> list
    def best_ask(self) -> list
```

**`add(order_id, side, price, qty)`** submits an order to buy (`side == "B"`) or sell (`side == "S"`) `qty`
units at `price` or better.

1. **Match.** An incoming buy can trade with resting sell orders priced at or below its limit; an incoming sell
   with resting buy orders priced at or above its limit. While the incoming order has quantity left and such an
   order exists, trade with the best one: the lowest price for an incoming buy, the highest price for an
   incoming sell, and within a price the earliest arrival. Each trade is for the smaller of the two remaining
   quantities, and it happens **at the resting order's price**.
2. **Rest.** If the incoming order still has quantity left when nothing more can match, the remainder joins the
   book at its limit price, behind every order already resting at that price.

Return the fills in the order they happened, each as `[resting_order_id, price, qty]`, or `[]` if there were none.

A resting order that is only partly filled stays in the book with its remaining quantity and **keeps its place**
in the queue.

**`cancel(order_id)`** removes a resting order, with whatever quantity it has left, and returns `True`. It
returns `False` and changes nothing if the id was never added, has been completely filled, or was already
cancelled.

**`best_bid()`** and **`best_ask()`** return `[price, total_qty]`: the highest resting buy price (lowest
resting sell price) and the total remaining quantity of all orders resting at that price. They return `None` if
that side of the book is empty.

### Example
```
book = OrderBook()
book.add(1, "S", 101, 5)     -> []
book.add(2, "S", 101, 4)     -> []
book.add(3, "S", 103, 9)     -> []
book.add(4, "B", 99, 10)     -> []                            # does not cross, so it rests
book.best_bid()              -> [99, 10]
book.best_ask()              -> [101, 9]                      # orders 1 and 2 together
book.add(5, "B", 102, 12)    -> [[1, 101, 5], [2, 101, 4]]    # trades at 101, not 102; 3 left over rest at 102
book.best_bid()              -> [102, 3]
book.best_ask()              -> [103, 9]
book.cancel(2)               -> False                         # already filled
book.cancel(5)               -> True                          # removes the 3 that were resting
book.best_bid()              -> [99, 10]
book.add(6, "S", 99, 4)      -> [[4, 99, 4]]
book.best_bid()              -> [99, 6]
```

### Constraints
- Order ids are positive integers and are never reused, even after a fill or a cancel. Prices and quantities
  are positive integers.
- There are no market orders, no order amendments and no self-trade checks: treat every order as coming from a
  different trader.
- Up to \(2 \times 10^5\) operations; aim for \(O(\log n)\) amortised per operation. Hidden tests run random
  streams of several hundred to a few thousand operations, and every return value must match exactly.

### What the interviewer is probing
- Do you get the rules right: who trades first, at whose price, and what happens to the remainder?
- Your choice of data structure: ordered by price, first-in-first-out within a price, and a cheap way to
  cancel an order in the middle of a queue.
- The invariants you can state and test: the book is never crossed after `add` returns, quantity is conserved,
  and a cancelled order never trades.
