### The idea
A percentile does not need the samples, only how many fall below each threshold. Fix the thresholds in advance,
spaced so that each bucket is a fixed *fraction* of its values wide, and a few thousand counters cover every
latency from 1 ns to centuries with about 1% resolution. "Keep the top \(s\) bits" is that spacing in binary, and
it reduces bucketing to a bit-width and a shift: no logarithm, no search, no branch beyond one comparison.

### Derivation
For \(v\) of bit width \(w > s\), let \(k = w - s\) (the bits dropped) and \(t = v \gg k\) (the kept bits, with
\(2^{s-1} \le t < 2^s\) because the leading bit is 1). Each bit width above \(s\) contributes \(2^{s-1}\)
buckets, one per value of \(t\), so with the \(2^s\) exact buckets first:

$$\text{index}(v) = 2^s + (k - 1)\,2^{s-1} + (t - 2^{s-1}).$$

The inverse recovers \(k\) and \(t\) from the index by a division and a remainder by \(2^{s-1}\), and the
bucket's largest value is \((t + 1)\,2^k - 1\). Values are at most \(2^{63} - 1\), so \(w \le 63\) and there are
\(2^s + (63 - s)\,2^{s-1}\) buckets: 64 for \(s = 1\), 3,712 for \(s = 7\), 28,160 for \(s = 10\).

For a percentile, the rank \(r = \max(1, \lceil \text{ppm} \cdot n / 10^6 \rceil)\) is `(ppm * n + 999999) / 1000000`
in integer arithmetic. Walk the counters with a running sum; the first index where it reaches \(r\) holds the
\(r\)-th smallest value. That is \(O(\text{buckets})\) per query, independent of \(n\).

### Sanity checks
- Relative error: a bucket's width over its smallest value is \(2^k / 2^{w-1} = 2^{1-s}\) at most, so
  \(s = 7\) reports a value at most 1.6% above the truth.
- `percentile(1000000)` is the top of the bucket of `max()`, so it is \(\ge\) `max()`, equal when the max is the
  top of its bucket or is below \(2^s\).
- Memory is \(8 \times 3712 \approx 30\) KB at \(s = 7\): it fits in L1 or L2 cache, so `record` stays a few
  nanoseconds.

### Usual mistakes
- Rank by `floor`, or a rank of 0 at `ppm = 0` (an index of \(-1\)).
- Computing the rank in floating point: `ceil(99.9 / 100 * 1000)` is 1000, not 999.
- Returning the lower edge of the bucket. Reporting the upper edge never understates a latency, which is the
  safe side for monitoring.
- `std::log2` to find the bit width: slower, and rounding near powers of two puts values in the wrong bucket.
- The edge `(t + 1) << k` near \(2^{63}\) in signed arithmetic; use `std::uint64_t`.
- `reset()` by assigning a new vector: it allocates, which is what the follow-up rules out. Use `std::fill`.

### Follow-ups an interviewer asks next
- Merge histograms from several threads? (Add the counters element by element: same scheme, same buckets. Each
  thread records into its own histogram, so nothing is shared on the hot path.)
- Values that could be negative (clock skew between machines)? (Clamp to 0 and count the clamped ones
  separately, or keep a mirrored histogram for negatives.)
- Report several percentiles at once? (One walk over the counters, with the ranks sorted.)
- Cheaper `record`? (`std::countl_zero` is one instruction, the counters can be 32-bit to halve the cache
  footprint, and the hot range can be special-cased if every latency is known to be below a bound.)
