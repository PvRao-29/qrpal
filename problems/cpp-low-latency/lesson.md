## Why this matters
Research code at a low-latency firm ends up inside a C++ system: a signal computed in the feed handler, a
parameter in the order path, a backtest that replays the book builder that trades. You need to read that code,
change it without slowing it down, and know why it looks the way it does: fixed-size arrays, integer prices, no
allocation after start-up. Python hides those choices; C++ makes you take them.

## From zero

**Values, references, pointers.** In Python every name refers to an object. In C++ `long long x = 5;` *is* the
eight bytes, and `long long y = x;` copies them. A **reference** `long long& r = x;` is another name for `x`
(it must be bound at once and never rebinds). A **pointer** `long long* p = &x;` holds an address; `*p` reads
through it, and it can be null or point at memory that is gone.

**Stack and heap.** Locals live on the stack: reserved by moving one register, freed automatically on return.
`new`, and every container that grows, asks the **heap** allocator. That is usually tens of nanoseconds, but
sometimes a lock or a page fault costs microseconds, and you cannot choose when. So hot-path code allocates
everything at start-up and reuses it.

**RAII.** An object's destructor runs when it goes out of scope, on every path out, including an exception. A
`std::vector` frees its memory in its destructor, a `std::unique_ptr` deletes what it owns, a lock guard
unlocks. Cleanup happens at a known moment, not when a garbage collector gets round to it.

**`std::vector` and `std::array`.** A vector is a pointer to a heap block, a size and a **capacity**. When
`push_back` exceeds the capacity it allocates a bigger block (twice the size in libc++), moves the elements and
frees the old block, so every pointer, reference and iterator into it now dangles. `v.reserve(n)` allocates
room for `n` up front: no reallocation until the size passes `n`. `std::array<long long, 8>` has its size fixed
at compile time and lives inline, on the stack or inside its owner, with no heap at all.

**Flat arrays beat hash maps when keys are small integers.** `std::unordered_map` is a table of buckets whose
elements are separate heap nodes: a lookup is a hash, then one or more pointer hops. `std::map` is a balanced
tree: \(\log_2 n\) hops. If the key is a price in ticks within a known band, `qty[price - min_price]` is one
load.

**Integer ticks.** A `double` cannot hold 0.1 exactly: `0.1 + 0.2 == 0.3` is false, and `1.15 / 0.05` is
22.999999999999996. Prices are therefore stored as `long long` counts of the tick size (101.25 at a tick of 0.05
is 2025), quantities as `long long`, and money in a fixed-point unit such as cents. A `long long` holds up to
\(2^{63} - 1 \approx 9.2 \times 10^{18}\).

**Cache lines.** Memory moves between RAM and the CPU in **64-byte lines** on x86 servers (Apple's M-series
chips use 128). An L1 hit costs about a nanosecond; a miss to main memory around a hundred. A loop over a
contiguous array uses every byte of each line it loads, and the prefetcher fetches the next lines early. A
linked list or tree pays a likely miss per node. That is why trading code is built on arrays.

**`std::optional<T>`.** Either a `T` or nothing (`std::nullopt`). Use it for "no best bid" instead of a magic
value: -1 and 0 are real prices somewhere. Check with `if (o)`, read with `*o`.

**`const` and passing by const reference.** `void f(std::vector<long long> v)` copies the whole vector (an
allocation and a memcpy) on every call. `void f(const std::vector<long long>& v)` passes an address and promises
not to modify it. A method marked `const`, such as `long long size() const`, promises not to change the object,
so it can be called on a `const` one.

**Templates.** `template <class T> T max_of(const std::vector<T>& v)` is a recipe: the compiler writes one
function per `T` you use, at compile time, with no runtime cost. The standard containers are templates, which
is why their errors mention `std::vector<long long, std::allocator<long long>>`.

**Undefined behaviour you will meet.** Some mistakes have no defined result, and the optimiser assumes they never
happen.

- Out-of-range indexing: `v[v.size()]` reads whatever is next in memory.
- **Signed** overflow: `x + 1 > x` can be compiled to `true` even when `x` is the largest `int` (it was, at
  `-O2`, on this machine). **Unsigned** arithmetic wraps modulo \(2^{64}\), which is defined and still a bug
  source: `std::size_t i = 0; i - 1` is \(2^{64} - 1\).
- Dangling references: a reference into a vector after it reallocated, or a reference to a local returned from a
  function.

The tests here are built with the standard library's checks on: an out-of-range `[]` on a container, `front()` on
an empty one, or reading an empty `optional` stops the test with an explanation. They do not catch a raw-array
overrun that stays in valid memory, a dangling reference (a test of this one read 5 where the element had been
1, with no error), signed overflow, or a data race.

**Reading a compiler error.** Read the **first** error, and in it the first line that names *your* file:
`solution.cpp:9:56: error: no viable conversion from 'std::optional<long long>' to 'long long'` means line 9,
column 56, and the types are the whole story: you used an `optional` where a value was needed, so write `*o`
(after checking it). An error inside `driver.cpp` means a name or signature does not match the statement.

## The moves
1. **Size it once.** Find the bound (band of prices, window, capacity), allocate in the constructor, never grow.
2. **Make the key an index.** Price minus band start, sequence number mod window, slot number in a pool.
3. **Integers until the last step.** Convert to `double` only for an answer that is truly real (a VWAP).
4. **Bound every intermediate.** Before multiplying, ask how large each factor can be; reach for `__int128` or
   a split when the product can pass \(2^{63}\).
5. **`const&` in, `optional` out.** Large inputs by const reference; "no answer" as `std::nullopt`.
6. **Prefer power-of-two sizes.** `i & (n - 1)` instead of `i % n`.

## Worked example
Average fill price of a list of fills, as a real number, or nothing if there were no fills:

```cpp
#include <optional>
#include <vector>

struct Fill { long long price_ticks; long long qty; };

std::optional<double> vwap_ticks(const std::vector<Fill>& fills) {   // const&: no copy of the input
    __int128 notional = 0;                       // price * qty can pass 2^63 over many fills
    long long volume = 0;
    for (const Fill& f : fills) {                // const&: no copy of each element
        notional += (__int128)f.price_ticks * f.qty;
        volume += f.qty;
    }
    if (volume == 0) return std::nullopt;        // no fills: no answer, not 0
    return (double)notional / (double)volume;    // floating point only for the final ratio
}
```

For fills (2025, 300) and (2026, 100), the notional is \(607{,}500 + 202{,}600 = 810{,}100\) and the volume 400,
so the answer is 2025.25 ticks, which at a tick of 0.05 is a price of 101.2625. The answer is not on the tick
grid, and that is fine: it is a statistic, not a price you trade at.

## Common traps
- Keeping a reference or pointer into a vector across a `push_back`.
- Taking a `std::string_view` of a temporary string: the string dies at the end of the statement.
- `1 << 40` overflows: the literal `1` is a 32-bit `int`. Write `1LL << 40`.
- `for (std::size_t i = n - 1; i >= 0; --i)` never ends: an unsigned number is always \(\ge 0\).
- `-7 / 2` is \(-3\) in C++ (truncation toward zero), not \(-4\) as in Python.
- A move constructor without `noexcept`: `std::vector` then **copies** your objects when it grows.
- Two threads writing two variables that share a cache line ("false sharing"): correct, and slow.

## Reading plan
The reading list has little C++, so most of this topic rests on standard references.

1. Max Dama on Automated Trading, §8.1 (Design Patterns), the event-driven pattern: the shape of the systems
   these problems are parts of.
2. Max Dama on Automated Trading, §8.2 (Common Specialized Patterns): session management and the finite state
   machine for working an order.
3. Max Dama on Automated Trading, §8.3 (APIs), §8.4 (Programming Language) and §8.5 (OS and Hardware Platform),
   for the latency tiers from home PC to exchange colocation.
4. cppreference.com: the pages for `std::vector` (read the iterator-invalidation notes), `std::optional`,
   `std::unordered_map`, the `<bit>` header and `std::memory_order`.
5. Stroustrup, *A Tour of C++* (the third edition covers C++20): the chapters on classes, containers and
   concurrency, as a compact tour of the language.

Then work the problems in order: the Easy ones need only this lesson; *Ring Buffer*'s notes are the best next
read before the Medium tier.
