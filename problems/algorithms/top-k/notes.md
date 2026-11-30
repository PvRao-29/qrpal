### The idea
To maintain "the best \(k\) so far" you only ever need to answer one question about them: *what is the weakest
member?* A new value either beats it (and replaces it) or is irrelevant. A structure that hands you its smallest
element in \(O(1)\) and replaces it in \(O(\log k)\) is a **min-heap**. It feels backwards (a min-heap to find the
largest), but the heap's top is the entry fee to the club.

### Derivation
1. Put the first \(k\) values in a min-heap (`heapq.heapify`, \(O(k)\)).
2. For each later value \(x\): if \(x >\) `heap[0]`, call `heapq.heapreplace(heap, x)`, which pops the smallest and
   pushes \(x\) in one \(O(\log k)\) sift. Otherwise do nothing.
3. Sort the \(k\) survivors descending: \(O(k \log k)\).

Total \(O(n \log k)\) time and \(O(k)\) extra space. The streaming class is the same loop turned inside out: `add`
is step 2, `current` is step 3 on a copy.

Honest comparison with `sorted(values, reverse=True)[:k]`, which is \(O(n \log n)\) time and \(O(n)\) space:

- For small fixed \(k\) most values fail the single test `x > heap[0]`, so the heap pass is close to one comparison
  per element. On the Complexity profile (\(k = 10\)) it is roughly ten times faster than the full sort at
  \(n = 128{,}000\). That factor is the \(\log n\) plus a constant; it grows very slowly, and both curves look
  almost straight. The difference that is impossible to miss is **memory**: \(O(k)\) against \(O(n)\).
- For \(k\) comparable to \(n\) the full sort (one call into C) is faster than the heap.
- On a stream there is no choice: you cannot sort what you cannot store.

### Sanity checks
- \(k \ge n\): the heap is just all the values, and the result is a full descending sort.
- All values equal: nothing ever beats the top; the result is \(k\) copies.
- A strictly increasing stream is the worst case: every value enters the heap, \(n\) sifts of \(\log k\).

### Usual mistakes
- Using a max-heap of everything and popping \(k\) times: correct, \(O(n + k \log n)\) time, but \(O(n)\) memory, so
  useless on a stream.
- `x >= heap[0]`: correct output, but ties cause needless sifts.
- Repeatedly calling `max` and `list.remove`: each is a full scan, \(O(nk)\).
- `heapq.heappush` then `heappop` when the heap is full: two sifts where `heapreplace` (or `heappushpop`) does one.
- Forgetting that `heap[0]` does not exist when \(k = 0\).

### Follow-ups an interviewer asks next
- *The \(k\) smallest?* Negate the values, or keep a max-heap of size \(k\) (store \(-x\)).
- *Only the \(k\)-th largest, not the sorted top?* Quickselect: \(O(n)\) expected time, but it needs the whole array.
- *Top \(k\) by notional, but return the trade ids?* Push tuples `(notional, id)`; comparisons use the first field
  and break ties on the second.
- *Top \(k\) over a sliding window rather than since the start?* Values now leave as well as arrive, which a plain
  heap cannot do; see the sliding-median problem for heaps with lazy deletion.
