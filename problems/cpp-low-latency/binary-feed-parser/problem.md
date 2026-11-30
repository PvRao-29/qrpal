---
title: Binary Feed Parser
difficulty: Hard
order: 11
minutes: 40
language: cpp
tags: market data, parsing, endianness
---
Exchanges publish their order books as a stream of small binary messages: "order 7 was added, buy 300 at -30",
"order 7 traded 120", "order 7 was deleted". A feed handler reads the bytes off the network, decodes each message
from a fixed layout and rebuilds the book. It runs on every packet, so it must be fast, and it reads data that
arrives from outside the process, so it must never read past the end of the buffer, whatever the bytes say. A
packet cut short by the network, or a length field that points beyond the data, has to be detected before the
first byte past the end is touched.

Write the decoder for the protocol below (it is modelled on the binary feeds exchanges actually publish, but
simplified and invented for this problem) and keep the book it describes.

### The wire format
The stream is a sequence of messages. Each one is a **length prefix** followed by the message:

| bytes | field |
|---|---|
| 2 | `L`: unsigned 16-bit, the number of bytes that follow (the type byte included) |
| `L` | the message: 1 byte of type, then the fields of that type |

Every message starts with a one-byte ASCII **type** and a **timestamp** (unsigned 48-bit, 6 bytes: nanoseconds
since midnight). All integers are **big-endian** (most significant byte first) and there is no padding between
fields.

| type | name | fields after the type and timestamp | total size |
|---|---|---|---|
| `'A'` | add order | order id (u64), side (1 byte, `'B'` or `'S'`), quantity (u32), price (i32) | 24 bytes |
| `'E'` | order executed | order id (u64), executed quantity (u32) | 19 bytes |
| `'X'` | order partly cancelled | order id (u64), cancelled quantity (u32) | 19 bytes |
| `'D'` | order deleted | order id (u64) | 15 bytes |

Prices are in ticks and **signed** (i32, two's complement): spread instruments trade at negative prices.

**Framing rules.** Parse messages from the start of the stream, in order.
- If fewer than 2 bytes are left for a length prefix, or `L` is 0, or `L` is larger than the number of bytes left
  after the prefix, the message is **truncated or malformed**.
- A message of a known type whose `L` is smaller than that type's size is **malformed**.
- At the first truncated or malformed message, stop. Everything before it stays applied, and `error` is the byte
  offset of that message's length prefix (counting from 0 at the start of the stream). If the whole stream
  parses, `error` is `std::nullopt`. A stream that ends exactly after a message is fine.

**The book.** Keep every resting order: its id, side, price and remaining quantity.
- `'A'` adds the order. Ids of live orders are unique, and the quantity is at least 1.
- `'E'` and `'X'` reduce the order's remaining quantity by the given amount, which is between 1 and the remaining
  quantity. An order whose remaining quantity reaches 0 is removed.
- `'D'` removes the order, whatever it had left.
- An `'E'`, `'X'` or `'D'` for an order id that is not in the book (never added, or already removed) is
  **ignored**: no change, no event. A feed handler that joins in the middle of the day sees these all the time.

**Events.** Every message that changes the book produces one event, `{timestamp, type, order_id, price, qty}`:

| message | price | qty |
|---|---|---|
| `'A'` | the order's price | the order's quantity |
| `'E'` | the resting order's price (the trade price, which the message itself does not carry) | the executed quantity |
| `'X'` | the order's price | the cancelled quantity |
| `'D'` | the order's price | the quantity it still had |

At the end, report the best bid (the highest price with a buy order resting) and best ask (the lowest price with
a sell order resting), each as `{price, total remaining quantity at that price}`, or `std::nullopt` for an empty
side. The book may be crossed; report it as it is.

### Signature
Headers: `<cstdint>`, `<cstring>` (for `std::memcpy`), `<vector>`, `<optional>`, `<utility>`. Use the structs
exactly as given; the starter has them.

```cpp
struct Event {
    long long timestamp;        // the message's timestamp
    char type;                  // 'A', 'E', 'X', 'D' (and 'U' in the follow-up)
    std::uint64_t order_id;
    long long price;            // in ticks, sign included
    long long qty;
};

struct FeedResult {
    std::vector<Event> events;                                  // in stream order
    std::optional<std::pair<long long, long long>> best_bid;    // {price, total quantity at that price}
    std::optional<std::pair<long long, long long>> best_ask;
    std::optional<std::size_t> error;                           // offset of the first bad length prefix
};

FeedResult parse_feed(const std::vector<std::uint8_t>& bytes);
```

The tests write the stream as a hex string and show the result as
`{"events": [[timestamp, "A", order_id, price, qty], ...], "best_bid": [price, qty], "best_ask": ..., "error": ...}`;
the driver converts both ways, so `parse_feed` sees raw bytes.

### Example, byte by byte

```
00 18                          L = 24
41                             'A'
00 00 00 00 03 e8              timestamp 1000
00 00 00 00 00 00 00 07        order id 7
42                             'B'
00 00 01 2c                    quantity 300
ff ff ff e2                    price 0xffffffe2 = 4294967266 as unsigned = -30 as signed

00 13                          L = 19
45                             'E'
00 00 00 00 05 dc              timestamp 1500
00 00 00 00 00 00 00 07        order id 7
00 00 00 78                    executed 120

00 18 41 00 00 00 00 07 d0 00 00 00 00 00 00 00 08 53 00 00 00 32 ff ff ff e7
                               add order 8 at 2000 ns: sell ('S' = 0x53) 50 at -25
```

```
events   = {1000, 'A', 7, -30, 300}, {1500, 'E', 7, -30, 120}, {2000, 'A', 8, -25, 50}
best_bid = {-30, 180}      best_ask = {-25, 50}      error = nullopt
```

Drop the last byte of that stream and the third message no longer fits: the first two are applied and
`error` is 47, the offset of its length prefix (26 + 21).

### Reading bytes in C++
- **Big-endian means you assemble the value yourself.** x86 and ARM are both little-endian, so the bytes of a
  `std::uint32_t` sit in memory in the opposite order from the wire. Build it with shifts:
  `v = v << 8 | p[k]` for each byte, most significant first. This works on any machine. (`std::byteswap` is
  C++23; this course uses C++20.)
- **Do not cast the buffer.** `*reinterpret_cast<const std::uint64_t*>(p)` reads bytes through a pointer of a
  type they are not: that breaks the strict-aliasing rule, and `p` may not be 8-byte aligned. Both are undefined
  behaviour. It often seems to work, which is the danger; the optimiser is allowed to assume it never happens.
  If you want a whole-word load, `std::memcpy(&v, p, 8)` into a local is the defined way to do it (compilers turn
  it into one load), followed by a byte swap.
- **Signed fields.** Read the price as a `std::uint32_t`, then convert: `static_cast<std::int32_t>(u)` keeps the
  bit pattern (guaranteed since C++20), and widening the `int32_t` to `long long` keeps the sign. Assembling the
  bytes straight into a `long long` gives 4294967266 instead of -30.
- **Check before you read.** Compare `L` with the bytes left *before* touching the message. The test build stops
  on an out-of-range `vector[]`, but a pointer walked past the end reads whatever is there.

### Follow-up: replace, unknown types and longer messages
Real protocols grow. Add three rules:

- `'U'` **replace** (31 bytes): timestamp (u48), old order id (u64), new order id (u64), quantity (u32), price
  (i32). The old order is removed and a new order with the new id, quantity and price is added **on the same
  side**. Event: `{timestamp, 'U', new_id, new price, new quantity}`. A replace of an id that is not in the book
  is ignored. The new id is never a live order's id.
- A message of an **unknown type** (any type byte other than `A`, `E`, `X`, `D`, `U`) is skipped whole, using
  its `L`: no event, and parsing continues with the next message. (`L` must still be at least 1 and fit.)
- A message of a known type whose `L` is **larger** than its size is parsed from its first bytes as usual, and
  the extra bytes at its end are skipped. This is how a protocol adds a field without breaking old readers.

### Constraints
- Up to \(10^6\) messages, \(3 \times 10^7\) bytes. Order ids in the tests are below \(2^{63}\); quantities use
  the full u32 range; prices the full i32 range.
- Parse in one pass, O(total bytes) plus the book's cost. Do not copy or erase the rest of the buffer per message:
  the benchmark grows the stream, and a copy per message is quadratic.
- Standard library only (`std::map` and `std::unordered_map` are fine for the book; the problem is the decoding).

### What the interviewer is probing
- Can you decode a fixed big-endian layout correctly, including a 6-byte field and a signed field?
- Do you bounds-check before reading, and stop cleanly with a precise error position on truncated input?
- Do you know why `reinterpret_cast` on a byte buffer is undefined behaviour, and what `memcpy` does instead?
- Do you see why length prefixes exist: skipping unknown messages, and adding fields without breaking readers?
