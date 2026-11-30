### The idea
The running median keeps two heaps facing each other: a max-heap `small` with the lower part of the data and a
min-heap `large` with the rest. In a sliding window a value also has to *leave*, and a binary heap can only
remove its top. The way out is **lazy deletion**: do not remove the departing entry, just *account* for it, and
throw it away later, when it happens to surface at the top of its heap. The tops are the only entries you ever
read, so dead entries buried below them do no harm.

### Derivation
Store entries as `(value, index)`. Two things follow: equal values become distinct and totally ordered, and an
entry is dead exactly when its index is \(\le i - \text{window}\), so no separate "to delete" table is needed.

Target: `small` holds the \(k + 1\) smallest **live** entries, where \(k\) is the sorted index you want
(\(k = \lfloor (w-1)/2 \rfloor\) for the median, \(k = \lfloor q(w-1) \rfloor\) for a quantile). Keep a counter
`n_small` of live entries in `small`; `len(small)` is useless because it includes the dead.

For each new value \(x_i\):

1. **Insert.** If \((x_i, i)\) is greater than the top of `small`, push it on `large`; otherwise push it on `small`
   and increment `n_small`.
2. **Retire.** The entry leaving is \((x_{i-w}, i-w)\). It is in `small` exactly when it is \(\le\) the top of
   `small` (everything in `small` is below everything in `large`). If so, decrement `n_small`. Do not touch
   the heaps.
3. **Prune.** While the top of either heap is dead, pop it.
4. **Rebalance.** If `n_small` is one too many, move the top of `small` to `large`; if one too few, move the top
   of `large` to `small`. Prune the heap you popped from.
5. **Read.** The top of `small` is the element at sorted index \(k\); the top of `large` is the one at \(k + 1\).

Invariant: after every step both tops are live, every entry of `small` (dead or alive) is below every entry of
`large`, and `n_small` \(= k + 1\). Each step does at most two pushes, and every pop removes something that was
pushed, so the whole run is \(O(n)\) heap operations: \(O(\log(\text{heap size}))\) amortised per step.

**Bounding the heaps.** Dead entries that never surface accumulate. On a rising series every departing value is
the smallest in the window and sits at the *bottom* of the max-heap forever, so the heaps grow to \(n\). Rebuild
both heaps from their live entries whenever their combined size exceeds about twice the window: \(O(w)\) work at
most once every \(w\) steps, so \(O(1)\) amortised. Then memory is \(O(w)\) and every operation is \(O(\log w)\).

### Sanity checks
- `window = 1` returns the series; an odd window never reads `large`.
- All values equal: the index tiebreak still gives a strict order, and the leaving entry is found on the correct
  side.
- Rising and falling series are the stress tests for the dead-entry bookkeeping; random data rarely exposes a bug
  in step 2.

### Usual mistakes
- Deciding which side the leaving value is on by comparing it with the *median* rather than with the top of
  `small`, or comparing values only: with ties the answer is ambiguous and the counter drifts.
- Balancing on `len(heap)` instead of the live count.
- Reading a top without pruning first, so a dead entry is reported as the median.
- Pruning only one heap after a move.
- Recomputing `sorted(window)` each step: \(O(n\,w \log w)\).

### The honest comparison with a sorted list
Keep the window in a sorted list; `bisect.insort` the new value, `bisect` to find and `del` the old one, read the
middle. Each step moves on average half the list: \(O(w)\) per step, \(O(nw)\) in total. But the moves are
`memmove` calls in C, and for windows up to a few thousand this is *faster* than the heaps in CPython. It also
passes this problem's tests. The Complexity profile (window \(= n/2\)) shows the truth: on the machine these
notes were written on, the sorted list is ahead up to \(n \approx 4{,}000\), roughly \(8\times\) behind at
\(n = 64{,}000\), and its curve bends upward like \(n^2\) while the heaps' stays close to a straight line.

### Follow-ups an interviewer asks next
- *An indexed structure instead of heaps?* If all values are known up front, rank-compress them and use a Fenwick
  tree of counts: add and remove are point updates, the \(k\)-th smallest is a binary descent, all \(O(\log n)\).
- *Rolling median absolute deviation?* A second sliding median, of \(|x - \text{median}|\); the reference point
  moves, so in practice people recompute it on a subsample or use the sorted-list method.
- *Approximate answer in \(O(1)\) memory?* A histogram over fixed price buckets with a running count; the median
  bucket moves by at most a few buckets per step.
- *Why not a rolling mean with outlier clipping?* Clipping needs a scale estimate, which the outliers also
  corrupt; the median needs none.
