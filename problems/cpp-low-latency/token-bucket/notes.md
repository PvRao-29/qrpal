### The idea
Choose a unit in which every refill is a whole number. A rate of \(r\) tokens per second is \(r\) billionths of a
token per nanosecond, so if the level is stored in **nano-tokens** (\(10^{-9}\) of a token), a gap of \(\Delta\) ns
adds exactly \(r\Delta\). Fractions never appear, so nothing is rounded and nothing is lost. The rest is guarding
two products that can overflow 64 bits.

### Derivation
State: `level` in nano-tokens, \(0 \le \text{level} \le C \cdot 10^9\) (at most \(10^{18}\), fits), and `last`, the
time of the last refill.

**Refill to `now`.** \(\Delta = \text{now} - \text{last}\), `room` \(= C \cdot 10^9 - \text{level}\). The bucket
fills up exactly when \(r\Delta \ge \text{room}\), that is when \(\Delta \ge \lceil \text{room} / r \rceil\). Test
that first: if true, `level = full`; otherwise \(r\Delta < \text{room} \le 10^{18}\), and the product is safe.
Then `last = now`.

**Consume \(k\).** If \(k > C\), false (before computing \(k \cdot 10^9\), which overflows for \(k = 10^{18}\)).
Otherwise succeed iff \(\text{level} \ge k \cdot 10^9\).

**Wait.** The bucket lacks \(\text{need} = k \cdot 10^9 - \text{level}\) nano-tokens and gains \(r\) per ns, so
\(d = \lceil \text{need} / r \rceil\), or 0 if need \(\le 0\). The cap never binds because \(k \le C\).
Integer ceiling of positive values: `(need + r - 1) / r`.

An equivalent design keeps whole tokens plus a remainder in units of "token·ns / s" (a numerator over \(10^9\)).
Same arithmetic, more code.

### Sanity checks
- Rate 3 per second: one token takes \(10^9/3 = 333{,}333{,}333.3\) ns, so 333333333 fails and 333333334 succeeds.
- Ten gaps of 100 ms at 1 per second make exactly one token. With `double` they make 0.9999999999999999.
- Over any window of length \(T\), at most \(C + rT/10^9\) tokens can be spent: the burst plus the rate.

### Usual mistakes
- `level += rate * dt` and then capping: at \(10^9\) per second a 10 s gap is \(10^{19}\) and signed overflow is
  undefined; in practice it wraps negative and the bucket empties.
- `tokens * 10^9` before rejecting a request larger than the capacity.
- Whole tokens with each refill rounded down: at 3 per second, polled every 300 ms, it never refills.
- Rounding the wait down: you poll one nanosecond early and are refused.

### Follow-ups an interviewer asks next
- Several limits at once (per second and per 10 s)? (One bucket each; send only if all agree, then take from all.)
- Thread-safe? (Keep it per session on one thread; otherwise pack the state in one atomic and compare-and-swap.)
- Which clock? (A monotonic one, `CLOCK_MONOTONIC` or the TSC; wall-clock time can jump backwards.)
- Messages weigh differently (a cancel is cheaper)? (Different `tokens` per message type, same bucket.)
