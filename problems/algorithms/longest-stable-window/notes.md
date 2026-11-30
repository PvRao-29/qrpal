### The idea
Two observations combine.

1. **Stability is inherited by sub-runs.** If a run is stable, every run inside it is too (its max can only be
   lower, its min only higher). So for each right end \(r\), let \(\ell(r)\) be the leftmost start that keeps
   \([\ell, r]\) stable. As \(r\) moves right, \(\ell(r)\) never moves left. That makes a **two-pointer** window
   valid: advance \(r\) one tick at a time, and advance \(\ell\) only as far as needed.
2. **The window needs its max and min after every move.** A window that both grows on the right and shrinks on the
   left is exactly what a **monotonic deque** maintains, one for the max and one for the min.

### Derivation
Keep `highs`, a deque of indices whose prices are strictly decreasing (front = window max), and `lows`, a deque
whose prices are strictly increasing (front = window min). For each new index \(r\) with price \(p\):

1. pop from the back of `highs` while the price there is \(\le p\), then append \(r\); pop from the back of `lows`
   while the price there is \(\ge p\), then append \(r\);
2. while `prices[highs[0]] - prices[lows[0]] > limit`: advance \(\ell\) by one and pop the front of either deque
   if its index is now \(< \ell\);
3. the window \([\ell, r]\) is the longest stable run ending at \(r\). If its length strictly beats the best so
   far, record \([\ell, r]\).

The longest stable run overall ends at some \(r\), and step 3 sees the longest run for each \(r\), so the maximum
is found. Updating only on a strict improvement keeps the first of several equally long runs: equal lengths at a
later \(r\) start later.

**Cost.** \(r\) advances \(n\) times and \(\ell\) at most \(n\) times in total. Each index enters each deque once
and leaves it at most once. So the nested loops do \(O(n)\) work altogether: amortised \(O(1)\) per tick.

### Sanity checks
- `limit = 0` gives the longest run of one repeated price.
- A limit at least as large as the global range gives \(n\).
- Step 2 always stops: a window of one tick has range \(0 \le\) limit, so the deques are never empty when read.
- On a slow drift (one tick every 8 steps, limit \(L\)) the answer is about \(8L\): long runs are precisely where a
  restart-from-every-start scan does \(n \times 8L\) work.

### Usual mistakes
- Comparing each new price with the *first* price of the run, or with the previous price. The band is defined by
  the run's max and min, which can both sit in the middle.
- Tracking a running max and min as two numbers. That works while the window only grows; the moment \(\ell\)
  advances past the max you have no idea what the new max is. The deques exist to answer that.
- Recomputing `max(window)` and `min(window)` after each move: \(O(n \cdot \text{run length})\).
- Advancing \(\ell\) but forgetting to drop deque fronts that fell out of the window.
- Jumping \(\ell\) straight past the offending extreme: tempting and sometimes right, but easy to get wrong when
  both extremes are stale. One step at a time is still \(O(n)\).

### Follow-ups an interviewer asks next
- *The same with a time limit instead of a tick count (longest stable interval in seconds)?* Identical window;
  measure length as \(t_r - t_\ell\) instead of \(r - \ell + 1\).
- *Count all stable runs?* For each \(r\) there are \(r - \ell(r) + 1\) stable runs ending at \(r\); sum them in the
  same pass.
- *An \(O(n \log n)\) alternative?* Binary-search the length; for a fixed length, rolling max and min (two deques,
  or a sparse table) tell you whether some window fits. Slower and longer, but it generalises.
- *Float prices?* The comparison `max - min <= limit` then suffers from rounding at the boundary; convert to
  integer ticks first, as here.
