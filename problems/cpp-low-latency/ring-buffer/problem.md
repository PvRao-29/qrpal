---
title: Ring Buffer
difficulty: Easy
order: 2
minutes: 15
language: cpp
tags: ring buffer, fixed capacity, queues
---
A market-data handler takes packets off the wire, decodes them and hands each update to whatever consumes it: a
book builder, a strategy, a logger. The two sides never run at exactly the same speed, so there is a queue between
them. That queue cannot be a `std::deque` or a `std::list`. Both ask the allocator for memory as they grow, which
means an unpredictable delay exactly when the market is busiest, and neither has an upper bound: if the consumer
stalls, the queue eats the machine.

The standard answer is a **ring buffer**: one array, allocated once, used as a circular queue. Memory is fixed,
every operation is a couple of index updates, and the data sits in one contiguous block.

Implement one for `long long` values (prices in ticks, sequence numbers, timestamps in nanoseconds):

```cpp
class RingBuffer {
public:
    explicit RingBuffer(std::size_t capacity);   // holds at most `capacity` values

    bool push(long long x);              // add x as the newest value; false, and no change, if the buffer is full
    std::optional<long long> pop();      // remove and return the oldest value; std::nullopt if the buffer is empty
    std::size_t size() const;            // how many values are stored now
    bool full() const;                   // size() == capacity
};
```

Values come out in the order they went in: first in, first out.

Two requirements, the ones an interviewer will ask you to defend:

- **O(1) per operation.** No shifting elements down, no loop over the buffer.
- **No allocation after the constructor.** Allocate the storage once (a `std::vector` sized in the constructor is
  fine) and never grow it.

### Example

```cpp
RingBuffer b(3);
b.push(10);   // true
b.push(20);   // true
b.push(30);   // true     the buffer is full
b.push(40);   // false    rejected, nothing changes
b.pop();      // 10       oldest first
b.push(40);   // true     goes into the slot 10 was in: this is the wrap-around
b.size();     // 3
b.pop();      // 20
b.pop();      // 30
b.pop();      // 40
b.pop();      // std::nullopt (shown as null in the test output)
```

### Follow-up: keep the latest
`push` refuses new data when the buffer is full. That is right for a queue of orders, where nothing may be lost
silently and the producer has to be told "no". For a window of recent ticks it is backwards: the newest value is the
one you want, and the oldest is the one to lose. Add:

```cpp
    void push_overwrite(long long x);                    // add x; if the buffer is full, drop the oldest to make room
    std::optional<long long> at(std::size_t i) const;    // the i-th oldest value (0 = what pop() would return);
                                                         // std::nullopt if i >= size()
```

```cpp
RingBuffer b(3);
b.push_overwrite(1);
b.push_overwrite(2);
b.push_overwrite(3);
b.push_overwrite(4);   // full, so 1 is dropped: the buffer holds 2 3 4
b.at(0);               // 2
b.at(2);               // 4
b.at(3);               // std::nullopt
b.pop();               // 2
```

The same O(1) and no-allocation requirements apply. All six methods can be mixed freely on one buffer.

### Constraints
- \(1 \le \text{capacity} \le 10^6\). Values are any `long long`, negative ones included.
- Up to \(2 \times 10^5\) operations in one test.
- "Nothing there" is `std::nullopt`, never a special value such as -1: every `long long` is a legal value.
- Standard library only. The tests are built with the standard library's bounds checks switched on, so an
  out-of-range `vector[]` stops the test with an error instead of returning garbage.

### What the interviewer is probing
- Can you keep the index arithmetic straight at the wrap, and tell a full buffer from an empty one?
- Do you know why this beats `std::deque` on a hot path: no allocation, bounded memory, contiguous storage?
- Do you reach for `std::optional` instead of a magic value, and mark the read-only methods `const`?
- What changes when the capacity is a power of two, and when the producer and the consumer are different threads?
