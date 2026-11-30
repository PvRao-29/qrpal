---
title: Bit Tricks
difficulty: Easy
order: 1
minutes: 15
language: cpp
tags: bit manipulation, powers of two, integer overflow
---
Low-latency code leans on a handful of bit operations. A ring buffer whose capacity is a power of two replaces
`i % n` (a division, tens of cycles) with `i & (n - 1)` (one cycle). A memory pool hands out blocks aligned to a
64-byte cache line. A book that keeps one bit per price level finds the next non-empty level by counting zero bits
instead of looping. Each of these is one line of code with an edge case that bites: zero, the top bit, and
arithmetic that silently wraps around at \(2^{64}\).

Write five functions on unsigned 64-bit integers (`std::uint64_t`, from `<cstdint>`):

```cpp
bool is_pow2(std::uint64_t x);                          // x is one of 1, 2, 4, ..., 2^63
int popcount(std::uint64_t x);                          // how many bits of x are 1
std::optional<int> lowest_set_bit(std::uint64_t x);     // index of the lowest 1 bit (0 = least significant);
                                                        //   std::nullopt if x == 0
std::optional<std::uint64_t> next_pow2(std::uint64_t x);    // the smallest power of two >= x;
                                                            //   std::nullopt if it does not fit in 64 bits
std::optional<std::uint64_t> align_up(std::uint64_t x, std::uint64_t a);
                                                        // the smallest multiple of a that is >= x;
                                                        //   std::nullopt if a is not a power of two,
                                                        //   or if that multiple does not fit in 64 bits
```

Conventions, so that every case has one answer:

- \(0\) is not a power of two, so `is_pow2(0)` is false, and `next_pow2(0)` is 1 (1 is \(2^0\), the smallest power
  of two, and it is \(\ge 0\)).
- `next_pow2(x)` is `std::nullopt` for every \(x > 2^{63}\): the answer would be \(2^{64}\).
- `align_up(x, a)` is `std::nullopt` when `a` is 0 or not a power of two (3, 6, 100, ...), and when the answer
  would be \(2^{64}\) or more. Multiples include 0, so `align_up(0, a)` is 0.
- Bit indices count from the least significant bit: in \(12 = 1100_2\), bit 2 and bit 3 are set, so
  `lowest_set_bit(12)` is 2.

### Example

```cpp
is_pow2(64);                        // true
is_pow2(96);                        // false   96 = 64 + 32
popcount(255);                      // 8
lowest_set_bit(40);                 // 3       40 = 101000 in binary
next_pow2(1000);                    // 1024
next_pow2(1024);                    // 1024    already a power of two
align_up(100, 64);                  // 128
align_up(128, 64);                  // 128
align_up(100, 48);                  // std::nullopt   48 is not a power of two
next_pow2(9223372036854775809ULL);  // std::nullopt   that is 2^63 + 1 (ULL: an unsigned long long literal)
```

C++20's `<bit>` header has `std::has_single_bit`, `std::popcount`, `std::countr_zero` and `std::bit_ceil`. You may
use them, but read their preconditions: `std::bit_ceil(x)` is undefined behaviour when the answer does not fit, so
it does not do the `nullopt` case for you. Writing each one by hand with `&`, `|`, `~`, `-` and shifts is the
better exercise, and the notes show how.

### Follow-up: find the next set bit in a bitmap
A book that keeps a price ladder can track which levels are non-empty in a bitmap: bit \(i\) is 1 when level
\(i\) has quantity. Bit \(i\) lives in `words[i / 64]`, at position `i % 64` of that word. Finding the best level
after the current one is then "the first 1 bit at or after position `from`":

```cpp
std::optional<std::size_t> next_set(const std::vector<std::uint64_t>& words, std::size_t from);
    // the smallest i >= from whose bit is 1; std::nullopt if there is none
    // (including when from >= 64 * words.size())
```

```cpp
std::vector<std::uint64_t> w = {0b1001, 0, 1ULL << 63};    // bits 0, 3 and 64 + 64 + 63 = 191 are set
next_set(w, 0);       // 0
next_set(w, 1);       // 3
next_set(w, 4);       // 191   word 1 is empty: skip it whole
next_set(w, 192);     // std::nullopt
```

Do it a word at a time, not a bit at a time: mask off the bits below `from` in the first word, then look at whole
words until one is non-zero.

### Constraints
- Inputs are any `std::uint64_t`, from 0 to \(2^{64} - 1\). The test format's integers stop at \(2^{63} - 1\), so
  `tests.py` writes larger values as decimal strings (`"18446744073709551615"`). The driver converts them: your
  functions only ever see `std::uint64_t`.
- `words` has at most \(10^5\) entries.
- Standard library only. Signed and unsigned arithmetic behave differently here: on `std::uint64_t`, overflow wraps
  around modulo \(2^{64}\) (defined, and the source of the edge-case bugs); on `long long` it is undefined behaviour.

### What the interviewer is probing
- Do you know `x & (x - 1)` (clear the lowest set bit) and `x & -x` (isolate it), and why they work?
- Do you check the edge cases out loud: 0, 1, the top bit, and the overflow in `x + a - 1`?
- Do you know what the `<bit>` functions guarantee, and where they have preconditions?
- Can you explain why a power-of-two size turns a modulo into a mask, and what that buys in a hot loop?
