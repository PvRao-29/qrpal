### The idea
A queue only ever touches its two ends, so the elements never need to move: it is enough to remember where the
oldest one sits and how many there are. Put the storage in one array of \(N\) slots, let the indices run forward
and wrap from slot \(N-1\) back to slot 0, and every operation becomes one read or write plus an index update.
Nothing is allocated after the constructor, so the worst case is the same as the average case.

### Derivation
Keep `head` (the slot of the oldest value) and `count` (how many values are stored). The values occupy slots
`head, head + 1, ..., head + count - 1`, all taken mod \(N\).

| operation | when allowed | what it does |
|---|---|---|
| `push(x)` | `count < N` | write slot `(head + count) % N`, then `count++` |
| `pop()` | `count > 0` | read slot `head`, then `head = (head + 1) % N`, `count--` |
| `at(i)` | `i < count` | read slot `(head + i) % N` |
| `push_overwrite(x)` on a full buffer | `count == N` | write slot `head`, then `head = (head + 1) % N` |

The last row is the only subtle one. When the buffer is full, the next free slot `(head + N) % N` *is* `head`:
the slot of the oldest value is exactly where the newest one belongs. Overwrite it, advance `head`, leave `count`
alone. It is the same as a `pop` followed by a `push`.

**Full or empty?** The textbook version stores `head` and `tail` (the next free slot) instead of a count. Then
`head == tail` when the buffer is empty, and again after \(N\) pushes, when `tail` has gone all the way round. Two
different states, one representation. There are three standard ways out:

1. **Store a count** (the reference solution). Simplest, and `size()` is free.
2. **Waste a slot.** Call the buffer full when `(tail + 1) % N == head`. \(N\) slots then hold \(N - 1\) values.
3. **Never wrap the indices.** Let `head` and `tail` count every pop and push since the start, as unsigned 64-bit
   numbers, and reduce them mod \(N\) only when indexing. Then `size = tail - head`, empty is `head == tail` and
   full is `tail - head == N`. This is the form lock-free queues use.

### Mask instead of mod
`% N` with an \(N\) the compiler cannot see is a hardware division: tens of cycles on older cores and still
several on the newest, against one cycle for an AND. If \(N\) is a power of two, `i % N == (i & (N - 1))`,
because \(N - 1\) is a mask of the low bits. So production ring buffers round the capacity up to a power of two
(`std::bit_ceil` in C++20) and mask. With scheme 3 it gets better still: unsigned overflow is harmless, because
\(2^{64}\) is a multiple of \(N\).

The reference solution takes another route that works for any capacity: `head < N` and `count <= N`, so an index
is always below \(2N\), and "mod \(N\)" is one compare and one subtract.

### Why it is fast
- **Contiguous storage.** Eight `long long` values share a 64-byte cache line, and both ends walk forward through
  memory, which is the pattern the hardware prefetcher is built for. A linked list pays one allocation and,
  typically, one cache miss per element.
- **Small and reused.** A 1,024-slot buffer is 8 KB. It stays in the L1 data cache however many million values
  pass through it.
- **No allocator.** `std::deque` asks for a new block each time one fills up. That call is usually fast and
  occasionally very slow (a lock, a page fault), and latency work is about the occasional case.

### Sanity checks
- The invariants `0 <= head < N` and `0 <= count <= N` hold after every operation. If you can break one on paper,
  the code is wrong.
- After \(N\) pushes into an empty buffer: `full()` is true, the next `push` returns false, \(N\) pops return the
  values in order and the next `pop` returns `nullopt`.
- After \(k\) complete laps `head` is back at 0, so the long hidden tests exercise the wrap thousands of times.
- Capacity 1 is the smallest case with every behaviour in it: each push fills the buffer and each pop empties it.

### Usual mistakes
- Using `head == tail` for both "empty" and "full".
- Stepping an index backwards with `(i - 1) % N`. With a signed `i` this is \(-1\) when `i == 0`. With an unsigned
  one it is \((2^{64} - 1) \bmod N\), which equals \(N - 1\) only when \(N\) is a power of two. Write
  `(i + N - 1) % N`.
- `pop` implemented as `erase(begin())` on a vector: correct, and O(n) per call. The Complexity view shows it.
- Storage that grows (`push_back`, `std::deque`, `std::queue`): correct, but it allocates on the hot path and has
  no bound.
- In `push_overwrite`, incrementing `count` past \(N\), or forgetting to advance `head`.
- `at(i)` indexed from the start of the array instead of from `head`.
- Returning \(-1\) or 0 for "empty". Both are legal values, and the tests push them.

### Two threads: the single-producer, single-consumer queue
The same structure is the standard lock-free queue between one producer thread and one consumer thread. What
changes:

- **No shared count.** Both threads would write it. Use scheme 2 or 3, so that only the producer writes `tail`
  and only the consumer writes `head`.
- **Atomic indices, in a fixed order.** The producer writes the slot first and then publishes it with
  `tail.store(t + 1, std::memory_order_release)`; the consumer reads `tail` with `memory_order_acquire`. The
  consumer does the mirror image with `head`. Each side loads its own index with `memory_order_relaxed`.
- **No false sharing.** Put `head` and `tail` on different cache lines (`alignas(64)`), or every push slows the
  consumer down and every pop slows the producer down.
- **Cached copies.** Each side keeps a private copy of the other side's index and reloads it only when the
  buffer looks full (or empty), which removes most of the traffic between the two cores.
- **No overwrite.** `push_overwrite` would make the producer move `head`, which belongs to the consumer. A
  "latest value wins" design needs something else, such as a sequence number per slot that lets a reader detect
  that it has been lapped.

There are no locks and no retry loops: each call finishes in a bounded number of steps.

### Follow-ups an interviewer asks next
- Why not `std::queue<long long>`? (It is a `std::deque` underneath: it allocates as it grows and has no bound.)
- Make it a template. (For a type with a destructor, a slot is raw storage: construct on push, destroy on pop,
  and move instead of copying.)
- The capacity is known at compile time. (`std::array<T, N>` inside the object: no heap at all, and a
  `static_assert` that \(N\) is a power of two.)
- Push or pop a batch. (At most two contiguous runs, before and after the wrap: two `memcpy` calls.)
- How would you monitor it in production? (Count rejected pushes or overwritten values, and track the
  high-water mark of `size()`: a ring that is ever full means the consumer is too slow.)
- More than one producer? (The producers now race for `tail`: a compare-and-swap on it, or a sequence number
  per slot. No longer a ten-line data structure.)
