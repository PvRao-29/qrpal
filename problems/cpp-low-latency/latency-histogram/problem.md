---
title: Latency Histogram
difficulty: Easy
order: 4
minutes: 20
language: cpp
tags: latency, fixed capacity, bit manipulation
---
A trading system timestamps every message on the way in and every order on the way out, and the difference is
its **tick-to-trade latency**. Nobody looks at the mean: what matters is the tail, the 99th and 99.9th
percentiles, because the slow cases are the ones that miss the trade. Storing every sample and sorting it is out
of the question on a hot path that sees millions of events a second: it allocates without bound, and a sort costs
\(O(n \log n)\) per report.

The standard tool is a **log-linear histogram** (the idea behind HdrHistogram): a fixed array of counters, one
per bucket, with buckets narrow for small values and wider for large ones, so that every bucket has the same
*relative* width. Recording is one index computation and one increment. Memory is fixed when the object is built.

### The bucket scheme
The histogram has a parameter \(s\) (`sub_bits`, the number of significant bits it keeps). Write a value \(v\)
in binary and let \(w\) be its number of binary digits (\(w = 0\) for \(v = 0\); in C++20, `std::bit_width(v)`
from `<bit>`).

- If \(w \le s\), the value has a bucket of its own, holding \(v\) alone.
- Otherwise, the bucket of \(v\) holds every value with the **same bit width and the same top \(s\) bits**: drop
  the lowest \(w - s\) bits. Its smallest value is \(v\) with those bits set to 0, and its largest is \(v\) with
  those bits set to 1.

With \(s = 3\):

| values | bucket width | buckets |
|---|---|---|
| 0 to 7 (\(w \le 3\)) | 1 | {0}, {1}, ..., {7} |
| 8 to 15 (\(w = 4\)) | 2 | 8–9, 10–11, 12–13, 14–15 |
| 16 to 31 (\(w = 5\)) | 4 | 16–19, 20–23, 24–27, 28–31 |
| 32 to 63 (\(w = 6\)) | 8 | 32–39, 40–47, 48–55, 56–63 |
| 512 to 1023 (\(w = 10\)) | 128 | 512–639, 640–767, 768–895, 896–1023 |

So 1000 \(= 1111101000_2\) keeps its top three bits 111, and its bucket is 896 to 1023. Every bucket above the
first \(2^s\) values is at most \(2^{1-s}\) of its smallest value wide: \(s = 7\) gives better than 1.6%
resolution from nanoseconds to centuries in under 4,000 counters.

### What to build

```cpp
#include <optional>
#include <vector>

class LatencyHistogram {
public:
    explicit LatencyHistogram(int sub_bits);        // 1 <= sub_bits <= 10
    void record(long long ns);                      // 0 <= ns <= 2^63 - 1
    long long count() const;                        // how many values have been recorded
    std::optional<long long> max() const;           // the largest value recorded, exactly; nullopt if none
    std::optional<long long> percentile(long long ppm) const;
};
```

**`percentile(ppm)`** takes the percentile in **parts per million**: 500,000 is the median, 990,000 the 99th
percentile, 999,900 the 99.99th. (Integers, so that the rank below has one exact answer; a `double` such as
\(99.9 / 100 \times 1000\) comes out as 999.0000000000001.) With \(n\) = `count()`:

1. The rank is \(r = \max\!\left(1, \left\lceil \text{ppm} \cdot n / 10^6 \right\rceil\right)\), computed in
   integers.
2. Take the \(r\)-th smallest recorded value (ranks start at 1) and return **the largest value of its bucket**.

`percentile` returns `std::nullopt` when nothing has been recorded. `0 <= ppm <= 1'000'000`.

You do not need the values themselves for step 2: walk the buckets in increasing order, adding up their counts,
and stop at the first bucket where the running total reaches \(r\).

Memory must not grow with the number of values recorded: allocate the counters in the constructor (their number
depends only on `sub_bits`) and never again. `record` must be O(1).

### Example

```cpp
LatencyHistogram h(3);
for (long long ns : {5, 9, 12, 13, 100, 1000}) h.record(ns);
h.count();               // 6
h.max();                 // 1000      exact, not the bucket edge
h.percentile(0);         // 5         rank max(1, 0) = 1: the smallest value, alone in its bucket
h.percentile(500000);    // 13        rank 3: the value 12, whose bucket is 12-13
h.percentile(800000);    // 111       rank ceil(4.8) = 5: the value 100, bucket 96-111
h.percentile(1000000);   // 1023      rank 6: the value 1000, bucket 896-1023
```

Note that `percentile(1000000)` is 1023 while `max()` is 1000: a percentile reports a bucket, not a sample.

### Follow-up: mean and reset

```cpp
    std::optional<double> mean() const;    // the exact mean of the recorded values (not of bucket edges); nullopt if none
    void reset();                          // forget everything: as if newly built with the same sub_bits
```

`reset()` must not allocate: a monitoring thread calls it at the end of every reporting interval. In every test
the sum of the recorded values stays below \(2^{63}\). Means are checked to a relative tolerance of \(10^{-9}\).

### Constraints
- At most \(2 \times 10^5\) operations per test. Values cover the full range, up to \(2^{63} - 1\).
- Bucket edges near \(2^{63}\) do not fit an expression such as `(m + 1) << shift` in a `long long`: do that
  arithmetic in `std::uint64_t`.
- Standard library only; `<bit>` (`std::bit_width`, `std::countl_zero`) is welcome.

### What the interviewer is probing
- Can you turn "keep the top \(s\) bits" into a bucket index with shifts, with no loop and no logarithm?
- Do you see why fixed memory and an O(1) `record` matter more than an exact answer for latency monitoring?
- Do you state the rank rule precisely, and avoid floating point where it changes the answer?
- How would you merge histograms from several threads, and why is that easy here?
