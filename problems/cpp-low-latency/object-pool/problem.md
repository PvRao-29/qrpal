---
title: Order Slot Pool
difficulty: Medium
order: 7
minutes: 20
timeout: 10
language: cpp
tags: memory, fixed capacity, handles
---
An order manager creates an object for every order it sends and throws it away when the order is filled or
cancelled: thousands of times a second, in bursts. Calling `new` and `delete` for each one puts the allocator on
the hot path (usually fast, occasionally very slow) and scatters the orders over the heap. The standard fix is a
**pool**: a fixed array of order slots allocated at start-up, plus a **free list** of the slots not in use.
Acquiring and releasing a slot are a couple of array operations.

A pool brings a danger of its own. The rest of the system refers to an order by its slot, and once that slot is
released and reused for a new order, an old reference to it now silently points at the wrong order: a
**use-after-free** without any memory error, which no tool will catch. The defence is a **generation counter**
per slot, bumped every time the slot is released, and **handles** that carry both the slot index and the
generation they were issued with. A handle whose generation no longer matches is stale, and the pool refuses it.

Implement it (`<cstdint>` for the integer types, `<optional>`, `<vector>`):

```cpp
class ObjectPool {
public:
    explicit ObjectPool(std::uint32_t capacity);    // slots 0 .. capacity - 1, all free

    std::optional<std::uint64_t> acquire();          // take a free slot and return its handle;
                                                     //   std::nullopt if every slot is in use
    bool release(std::uint64_t handle);              // free the slot; true only if the handle is valid
    bool valid(std::uint64_t handle) const;          // does the handle name a slot that is in use now?
    std::size_t in_use() const;                      // number of slots acquired and not yet released
};
```

**Handles.** A handle is `(generation << 32) | index`: the slot index in the low 32 bits and the slot's
generation in the high 32. Every slot's generation starts at 0 and goes up by one each time the slot is
**released** (a `std::uint32_t`, so it would wrap after \(2^{32}\) releases; the tests never get there). A handle is
valid when its index is below `capacity`, that slot is in use, and its generation equals the slot's generation.
`release` of an invalid handle (stale, released twice, an index out of range, a generation never issued) returns
false and changes nothing.

**Which slot `acquire` takes.** The free list is a **stack** (last in, first out). At construction it holds every
slot, with slot 0 on top, then slot 1, and so on: so a fresh pool hands out 0, 1, 2, ... in order. `release` puts
the slot on top, so the next `acquire` reuses the slot released most recently. (That slot's memory was touched a
moment ago and is probably still in cache.)

### Example

```cpp
ObjectPool p(3);
p.acquire();          // 0              slot 0, generation 0
p.acquire();          // 1
p.release(0);         // true           slot 0 is free; its generation is now 1
p.valid(0);           // false          that handle is stale
p.acquire();          // 4294967296     slot 0 again, generation 1: (1 << 32) | 0
p.acquire();          // 2
p.acquire();          // std::nullopt   all three slots are in use
p.release(0);         // false          stale: slot 0 is in use, but by generation 1
p.release(4294967296);  // true
p.release(4294967296);  // false        released twice
p.release(7);         // false          there is no slot 7
p.in_use();           // 2              slots 1 and 2
```

### Follow-up: store something in the slot
A pool exists to hold data. Give every slot a `long long` (in a real system, the whole order record):

```cpp
    bool set(std::uint64_t handle, long long value);             // false, and no change, if the handle is invalid
    std::optional<long long> get(std::uint64_t handle) const;    // std::nullopt if the handle is invalid
```

A freshly acquired slot holds 0, whatever its previous owner stored there.

### Constraints
- \(1 \le\) `capacity` \(\le 10^6\). Up to \(2 \times 10^5\) operations in one test. Handles passed in can be any
  value below \(2^{63}\).
- O(1) per operation, and nothing allocated after the constructor.
- Standard library only. The tests are built with the standard library's bounds checks switched on: an index
  taken from a handle and used without checking it against the capacity stops the test with an error.

### What the interviewer is probing
- The free list: why a stack of indices makes acquire and release O(1), and why LIFO is the cache-friendly order.
- Handles versus pointers: what a generation counter catches that a debugger and the checked build do not.
- Input validation on the hot path: a handle comes from elsewhere in the system and must be checked before use.
- What happens at the limits: an exhausted pool, a double release, a generation that wraps around.
