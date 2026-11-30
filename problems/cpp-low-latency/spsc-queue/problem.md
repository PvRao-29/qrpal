---
title: Lock-Free SPSC Queue
difficulty: Hard
order: 12
minutes: 40
timeout: 20
language: cpp
tags: concurrency, atomics, queues
---
A trading process usually pins its work to a few threads, each on its own core: one decodes market data, one runs
the strategy, one talks to the exchange. Between each pair sits a queue with exactly one writer and one reader. A
`std::mutex` would make it correct, but under contention a mutex can put a thread to sleep in the kernel, and
waking it costs microseconds, which is longer than the work itself. The standard answer is a **single-producer,
single-consumer (SPSC) lock-free queue**: a ring buffer whose two indices are atomic, so the two threads hand values
over without ever blocking each other.

Build one for `long long` values. Headers: `<atomic>`, `<optional>`, `<vector>`, `<cstddef>`, `<cstdint>`.

```cpp
class SpscQueue {
public:
    explicit SpscQueue(std::size_t capacity);   // a power of two; holds up to `capacity` values

    bool try_push(long long x);                 // producer thread only: false, and no change, if full
    std::optional<long long> try_pop();         // consumer thread only: the oldest value, or std::nullopt if empty
    std::size_t size() const;                   // values stored (exact when the other thread is idle)
    bool empty() const;                         // size() == 0
    std::size_t capacity() const;               // the constructor's argument
};
```

Values come out in the order they went in. The queue holds exactly `capacity` values: a design that leaves one
slot empty to tell full from empty would hold `capacity - 1`, and fails the tests.

### Part 1: one thread
The first tests call every method from a single thread, like the ring-buffer problem: fill to capacity, get
rejected, wrap around many times, capacity 1.

```cpp
SpscQueue q(2);
q.try_push(10);   // true
q.try_push(20);   // true
q.try_push(30);   // false    full: holds exactly 2
q.try_pop();      // 10
q.try_push(30);   // true     the freed slot is reused
q.size();         // 2
q.try_pop();      // 20
q.try_pop();      // 30
q.try_pop();      // std::nullopt
```

### Part 2: two real threads
The tests then call `stress(n, capacity)`, which is in the test driver, not in your file. It builds one queue,
starts a producer thread that pushes 1, 2, ..., n (retrying `try_push` while the queue is full) and a consumer
thread that pops n values (retrying `try_pop` while it is empty), and returns `[count, sum, in_order]`. A correct
queue gives `[n, n(n+1)/2, true]` on every run, however the threads happen to be scheduled. If values are lost,
duplicated, reordered or read before they were written, the answer is different; if the queue stops making
progress, `stress` gives up after 2 seconds and returns what it counted.

### What "lock-free" asks of you
`std::atomic<std::uint64_t>` is an integer that two threads can read and write at the same time without a data
race. Its `load` and `store` take a **memory order**, which says what else the other thread is guaranteed to see:

- `store(v, std::memory_order_release)`: every write this thread made *before* the store is visible to a thread
  that reads `v` with an acquire load.
- `load(std::memory_order_acquire)`: after it, this thread sees everything the releasing thread wrote before
  its store.
- `std::memory_order_relaxed`: atomic, but no ordering of anything else. Enough for reading a counter that only
  your own thread writes.

The design to aim for:

1. Two counters that only grow, `head` (pops so far) and `tail` (pushes so far), as `std::atomic<std::uint64_t>`.
   The queue holds `tail - head` values and counter `c` lives in slot `c & (capacity - 1)`.
2. Only the producer writes `tail`; only the consumer writes `head`. No shared count: both threads would write it.
3. Producer: check for room, write the slot, *then* publish it with `tail.store(t + 1, release)`. Consumer: read
   `tail` with an acquire load, read the slot, *then* hand it back with `head.store(h + 1, release)`.
4. Put `head` and `tail` on different 64-byte cache lines (`alignas(64)`), so that the two cores do not keep
   stealing one line from each other.

No mutex, no loop inside `try_push` or `try_pop`: each call finishes in a fixed number of steps. The tests cannot
tell a lock from an atomic, so a `std::mutex` around a `std::deque` passes them. It is not the exercise.

### Constraints
- `capacity` is a power of two, \(1 \le\) `capacity` \(\le 2^{20}\). Values are any `long long`.
- Part 1 tests run up to \(2 \times 10^4\) calls; `stress` moves up to \(2 \times 10^6\) values (the reference
  takes about 30 ms for that).
- No allocation after the constructor; standard library only.
- The test build checks container bounds but has no race detector, so a race is found only if it changes the
  answer while the tests run. Passing is evidence, not proof. On your own machine, `-fsanitize=thread` finds
  races directly.

### What the interviewer is probing
- Do you know why one writer per index removes the need for a lock, and why a shared count breaks it?
- Can you explain release/acquire in your own words: what is published, and what the reader is promised?
- Do you put the slot write before the publishing store, and the slot read before the store that frees it?
- Do you know false sharing, why the counters sit on separate cache lines, and what caching the other side's
  index saves?
