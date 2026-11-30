### The idea
Most of the window is dead weight. If a newer tick is at or below an older one, the older one can never be the
minimum again: the newer tick is no larger **and** stays in the window longer. Discard every such dominated value
and what remains, oldest first, has strictly increasing prices. The minimum is always at the front.

### Derivation
Keep a double-ended queue of candidates (indices, oldest at the front). For each new value \(x_i\):

1. **Dominate.** Pop from the *back* while the candidate there is \(\ge x_i\); then append \(i\).
2. **Expire.** Pop from the *front* if that index has left the window (index \(\le i - \text{window}\)).
3. **Read.** The front is the minimum of the current window.

Invariant: the deque holds exactly the values of the window that are smaller than everything after them, so it is
increasing from front to back, and its front is the window minimum.

**Cost.** One step may pop many candidates, but each index is appended once and popped at most once over the
whole run. Total work \(\le 2n\): \(O(n)\) overall, \(O(1)\) *amortised* per tick, independent of the window.
Memory is at most the number of ticks in one window.

**Time-based window.** Store (time, price) pairs and expire from the front while the front's time is
\(\le t - \text{horizon}\). A `while`, not an `if`: a quiet spell can expire many ticks at once. The new tick was
just appended, so the deque is never empty when you read it.

### Sanity checks
- Falling prices: every new tick wipes the deque; it always holds one element.
- Rising prices: nothing is ever dominated; the deque holds the whole window and the front expires every step.
  This is the worst case for "keep the minimum and rescan when it leaves", which then rescans on **every** step.
- `window = 1` returns the series; `window = n` returns the single overall minimum.

### Usual mistakes
- `min(xs[i:i + window])` in a loop: \(O(n \cdot \text{window})\). With \(n = 300{,}000\) and a window of half of
  it that is about \(2 \times 10^{10}\) comparisons.
- Caching the minimum and rescanning only when it expires: fast on noise, quadratic on a trend. Benchmarks on
  random data hide this.
- Using a list and `pop(0)` for the front: each `pop(0)` shifts the whole list. Use `collections.deque`.
- Expiring with `<` instead of `<=` (or the reverse), which makes the window one tick too long or too short.
- Popping only strictly larger values: correct, but equal values pile up; popping `>=` keeps the deque strict.

### Follow-ups an interviewer asks next
- *Rolling maximum?* The mirror image: keep a decreasing deque.
- *Rolling range (max minus min)?* Two deques side by side; this is the engine of the longest-stable-window
  problem.
- *Why not a heap?* A heap with lazy deletion gives \(O(\log n)\) per tick and works, but the deque is \(O(1)\)
  amortised and simpler.
- *Rolling sum or mean?* Easier: add the new value and subtract the one leaving. A minimum has no "subtract",
  which is why it needs the deque. (Float sums drift over long runs; see the lesson's traps.)
