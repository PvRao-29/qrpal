### The idea
At any moment the only messages worth holding have numbers in one window, `next` to `next + window - 1`. A window
of \(W\) consecutive integers hits every residue mod \(W\) exactly once, so `seq % W` is a perfect hash for the
held messages: a ring of \(W\) slots, each tagged with the number it holds, is the whole buffer. Everything else
is getting the order of the rules right and noticing that "move `next` up one at a time" describes the result,
not the algorithm.

### Derivation
Keep `next`, a ring `slot[W]` of {seq, payload} (seq = \(-1\) for empty), a count of held messages, and the
list of lost ranges.

1. **Duplicate or late:** `seq < next`, or `slot[seq % W].seq == seq`. Return nothing.
2. **Window move**, when `seq >= next + W`. The new start is `target = seq - W + 1`. Every number in
   `[next, target)` is delivered if held, lost if not. Held messages sit below `next + W`, so scan only
   `[next, min(target, next + W))` slot by slot, and declare `[next + W, target)` lost as one range if it is
   non-empty. Cost \(O(W)\), whatever `seq - next` is.
3. **Store** the message, only now. Its slot may still hold a message from the old window, numbered
   `seq - kW` for some \(k \ge 1\), which is below `target`: step 2 has just delivered it. Storing first would
   overwrite it.
4. **Deliver** while `slot[next % W].seq == next`.

Losing a range: if it starts right after the last range ends, extend that range; otherwise append. Losses happen in
increasing order, so this keeps the ranges maximal. `skip_gap` finds the lowest held number by scanning up from
`next + 1` (at most \(W\) slots), loses everything below it, then delivers.

### Sanity checks
- Every number is accounted for exactly once: delivered, lost, held, or still above everything seen.
- With `window = 1` nothing is ever held: a message is either `next` or it forces everything before it out.
- In the Complexity view the ring is about 5 times faster than a `std::map` of held messages at \(n = 64{,}000\),
  and the map's time per message grows with the window.

### Usual mistakes
- Storing before moving the window: the slot collision above silently replaces a message that should have been
  delivered.
- `>` instead of `>=` in the window test: the window is then one slot too wide.
- Keeping the last copy of a duplicate. The A and B lines carry identical messages, so it hardly matters for
  data, but it breaks "each message exactly once" if an implementation delivers on both.
- Moving `next` one number at a time: a reconnect that jumps \(10^{12}\) numbers never finishes.
- Recording each lost number separately instead of as ranges.

### Follow-ups an interviewer asks next
- What do you do with a lost range? (Ask the exchange's retransmission server for it, if there is one and the
  gap is small; otherwise drop the book and rebuild it from a snapshot, then replay the held messages.)
- Two lines, A and B? (Feed both into the same object: whichever copy arrives first is delivered, the other is
  a duplicate. That is "line arbitration".)
- Avoid the `std::vector` returned per call? (Pass a callback, or a reusable output buffer: on a hot path, no
  allocation per message.)
- Sequence numbers that wrap at \(2^{32}\)? (Compare with modular arithmetic: `(int32_t)(a - b) < 0` means `a` is
  before `b`, valid while the two are less than \(2^{31}\) apart.)
