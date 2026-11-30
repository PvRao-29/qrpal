### The idea
Keep one read position and treat the buffer as untrusted. Before each read, prove the bytes exist: two for the
length, then `L` for the message, then the type's fixed size inside those `L`. After those three checks every
field sits at a fixed offset, and decoding is straight-line code. The length prefix does the rest:
`pos += 2 + L` steps over unknown types and over bytes a newer protocol version added.

### Derivation
With `n` bytes and position `pos`:

1. `n - pos < 2`: error at `pos`.
2. `L = b[pos] << 8 | b[pos + 1]`. If `L == 0` or `L > n - pos - 2`: error at `pos`. (Subtracting known-ordered
   values never overflows; `pos + 2 + L > n` is the same test written the risky way.)
3. `m = &b[pos + 2]`. If `m[0]` is a known type and `L < size`: error at `pos`.
4. Decode at fixed offsets: timestamp at `m + 1` (6 bytes), order id at `m + 7` (8), then the type's own fields.
5. Apply to the book, emit the event, `pos += 2 + L`.

A big-endian field of \(k\) bytes is \(\sum_i b_i \, 256^{k-1-i}\): the loop `v = v << 8 | p[i]`. The price is
that 32-bit pattern read as two's complement, `static_cast<std::int32_t>(u)`, so `ff ff ff e2` is
\(4294967266 - 2^{32} = -30\).

`E`, `X` and `D` carry only the id, so the handler needs id → order to know the price. That is why a feed
handler keeps an order map even when it publishes only price levels.

### Why not cast the buffer
`*reinterpret_cast<const std::uint64_t*>(p)` reads `uint8_t` objects through a `uint64_t` (a strict-aliasing
violation) at an address that is usually not 8-byte aligned. Both are undefined behaviour. ARM and x86 allow
unaligned loads in hardware, so on this Mac the cast-and-byteswap version passes every test: the checked build
cannot see it, and the optimiser may still break it one day. `std::memcpy(&v, p, 8)` says the same thing legally
and compiles to the same single load; follow it with a byte swap (`__builtin_bswap64` now, `std::byteswap` in
C++23).

### Sanity checks
- The worked example: frames of 26, 21 and 26 bytes, so the third prefix is at offset 47.
- An empty stream, and one that ends exactly after a frame, parse with no error.
- Quantity is conserved: adds minus executions, cancels and deletes equals what rests in the book.

### Usual mistakes
- Decoding little-endian, or building the price straight into a `long long` (4294967266 instead of -30).
- Reading the message before checking `L` against the bytes left.
- Advancing by the type's size instead of by `L`: wrong on the first message with extra bytes.
- Reporting the offset of the type byte (`pos + 2`) instead of the length prefix.
- Copying or erasing the consumed part of the buffer per message: correct, and O(n²). The benchmark shows it.

### Follow-ups an interviewer asks next
- Packets can be lost or reordered. (Each packet has a sequence number; a gap triggers a retransmission request
  or a snapshot: see sequence-recovery.)
- Make it faster. (One `switch` on the type, fixed offsets, nothing allocated per message: reserve the event
  vector, or hand each event to a callback instead of storing it.)
- How do you test a parser? (Round-trip against an independent encoder, as these tests do, then fuzz it: random
  bytes must never crash it or read out of bounds.)
