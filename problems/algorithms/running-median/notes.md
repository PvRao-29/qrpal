### The idea
The median is determined by two numbers: the largest value of the lower half and the smallest value of the upper
half. You never need the halves sorted, only their extreme elements, and "give me the extreme element, let me
insert in \(O(\log n)\)" is exactly what a heap does. So keep **two heaps facing each other**.

### Derivation
- `low`: a max-heap with the smaller half (Python's `heapq` is a min-heap, so store \(-x\)).
- `high`: a min-heap with the larger half.

Invariants after every `add`:

1. every value in `low` \(\le\) every value in `high`;
2. `len(low)` is `len(high)` or `len(high) + 1`.

`add(x)`: push \(x\) into `low` if \(x \le\) top of `low` (or `low` is empty), otherwise into `high`. That keeps (1).
If (2) is now broken, move one top element across: a pop and a push, \(O(\log n)\).

`median()`: if `low` has one more element, its top is the middle value; otherwise the answer is the mean of the two
tops. \(O(1)\).

### Sanity checks
- After 1, 2, 3, 4 values the sizes of (`low`, `high`) are (1, 0), (1, 1), (2, 1), (2, 2).
- An increasing stream sends every value to `high` and then moves one across every second step; a decreasing
  stream is the mirror image. Neither is a bad case.
- Adding one enormous value changes the median by at most one position in the sorted order, however large the
  value is. A mean would move by (value)/n.

### Usual mistakes
- Comparing the new value with the wrong top, or with a stale median, which breaks invariant (1) when values
  repeat.
- Forgetting the negation when reading the top of `low`.
- Returning the lower middle (or an integer) for an even count.
- `sorted(self.data)` in `median()`: \(O(n \log n)\) per query, \(O(n^2 \log n)\) for a query per add.

### What about a sorted list?
`bisect.insort` keeps a list sorted; the median is then an index lookup. The search is \(O(\log n)\) but the insert
shifts on average half the list, so `add` is \(O(n)\). The shift is a single `memmove` in C, though, and at the
sizes in this problem's tests it finishes comfortably: this version passes. Run the Complexity profile on both:
the heaps stay flat per operation while the sorted list's per-operation time grows with \(n\). It is level with
the heaps up to a few thousand values and roughly ten times slower at 128,000. Knowing that a "worse" complexity
can be good enough at small \(n\), and where it stops being so, is part of the answer.

### Follow-ups an interviewer asks next
- *Values also leave (a sliding window)?* Heaps cannot delete from the middle; use lazy deletion. That is the
  sliding-median problem.
- *Any quantile \(q\), not the median?* Keep the heap sizes in ratio \(q : 1 - q\) instead of equal.
- *Too much data to store?* An exact median needs \(\Theta(n)\) memory in the worst case; use a sketch (P-square,
  t-digest) or a histogram and accept an approximation.
- *Why is the median robust?* Its breakdown point is 50%: half the data must be corrupted to move it arbitrarily;
  for the mean one bad point is enough.
