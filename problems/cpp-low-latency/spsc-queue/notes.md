### The idea
A lock is needed when two threads write the same thing. Arrange that they never do: the producer is the only
writer of `tail` and of the free slots, the consumer the only writer of `head`, and a slot changes hands only
through one of those two counters. Then each side needs one thing from the other: "has that write *finished*?"
That is exactly what a release store and an acquire load of the same atomic promise.

### Derivation
Counters grow forever (`std::uint64_t` would take centuries to wrap, and the wrap is harmless anyway because
\(2^{64}\) is a multiple of the capacity). Size is `tail - head`, full is `tail - head == capacity`, empty is
`head == tail`, so every slot is usable.

Push, on the producer:
1. `t = tail.load(relaxed)`: only this thread writes `tail`.
2. `h = head.load(acquire)`; if `t - h == capacity`, return false. The acquire pairs with the consumer's release
   of `head`, so the consumer's read of the slot we are about to reuse has finished.
3. `slot[t & mask] = x`, then `tail.store(t + 1, release)`: the slot write cannot move after this store.

Pop, on the consumer: mirror image. `tail.load(acquire)` pairs with step 3, so the slot read sees `x`, not an older
value; read the slot; then `head.store(h + 1, release)`.

**Cached indices.** In steady state the producer does not need the real `head`, only some value it has seen:
`head` never decreases, so a stale copy can only make the queue look *fuller* than it is. Reload it only when
the cached copy says full. The consumer does the same with `tail`. Then most calls touch only lines the calling
core already owns.

**False sharing.** Cores move memory in 64-byte lines. If `head` and `tail` share one, every push invalidates the
consumer's copy and every pop the producer's, although neither reads the other's field on most calls:
`alignas(64)` on each.

### What a data race looks like
- **Stale or torn values.** With relaxed ordering everywhere, the consumer can see `tail` advance before it sees
  the slot write. x86 hardware keeps stores in order, so there only the compiler can break it and the bug hides;
  ARM hardware reorders too. On the Apple silicon machine these tests were built on, a relaxed-everywhere queue
  failed every stress test in 20 of 20 runs.
- **Hoisted loads.** With plain `std::uint64_t` counters the compiler may assume no other thread writes them,
  read `tail` once, and spin on the stale copy forever. (That is why `stress` has a deadline.)
- **Nothing at all**, most of the time. That is the danger.

The checked build bounds-checks containers but has no race detector: no sanitizer is used. A race is caught here
only if it corrupts a result during the run. ThreadSanitizer (`-fsanitize=thread`) instruments every access and
reports the race itself; use it on your own machine.

### Sanity checks
- Single-threaded, it must behave exactly like the ring buffer.
- `size()` from a third point of view is a snapshot: read `head` first, then `tail`, so `tail >= head`, but both
  may have moved by the time you use it.

### Usual mistakes
- A shared `count` that both threads increment.
- Publishing before writing (`tail.store` above the slot write), or freeing before reading.
- Wasting a slot to separate full from empty; the counters already do that.
- `head` and `tail` side by side, no `alignas`.

### Follow-ups an interviewer asks next
- Batch: push \(k\) values with one release store. (Fewer fences and cache-line transfers per value.)
- Many producers? (They race for `tail`: a CAS loop, or per-slot sequence numbers as in Vyukov's MPMC queue.)
- Why not `seq_cst` everywhere? (Correct, but on x86 a seq_cst store is an `xchg`, a full barrier, on every push.)
