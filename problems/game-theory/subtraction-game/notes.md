### The idea
Classify positions as lost (P: the **p**revious player wins) or won (N: the **n**ext player wins): a position is
lost iff every move leads to a won one. For a sum of independent games that table would be huge, so compress each
heap to one number, its Grundy value, which behaves exactly like a Nim heap of that size. Sums of Nim heaps are
solved by XOR.

### Derivation
**Single heap.** \(g(x) = \operatorname{mex}\{g(x - s) : s \in S, s \le x\}\). A position is lost iff \(g = 0\): from
\(g = 0\) every move reaches a non-zero value; from \(g > 0\) some move reaches 0 (by the definition of mex).

**Nim.** For heaps \(h_1, \dots, h_k\) the position is lost iff \(h_1 \oplus \dots \oplus h_k = 0\). From XOR 0, any
move changes exactly one heap and hence the XOR. From XOR \(X \ne 0\), take the heap whose binary expansion has a 1
in the top bit of \(X\): \(h_i \oplus X < h_i\), so reduce it to that.

**Sprague–Grundy.** Any impartial game is equivalent to a Nim heap of size \(g\), so a sum is lost iff the XOR of the
Grundy values is 0, and a winning move changes one component from \(g_i\) to \(g_i \oplus X\) (by mex, every
smaller value is reachable).

**Periodicity.** \(g(x)\) depends only on the previous \(\max S\) values, each at most \(|S|\), so the sequence is
eventually periodic. \(S = \{1, \dots, k\}\): \(g(x) = x \bmod (k + 1)\). \(S = \{1, 3, 4\}\): \(0, 1, 0, 1, 2, 3, 2\)
repeating with period 7.

### Sanity checks
- \([3, 4, 5]\): \(011 \oplus 100 \oplus 101 = 010\); heap 3 becomes \(3 \oplus 2 = 1\).
- \([1, 2, 3]\): XOR 0, lost.
- A single Nim heap: take everything. Two equal heaps: lost (mirror the opponent).

### Usual mistakes
- Adding Grundy values instead of XOR-ing them.
- Treating "is the total a multiple of 4" as the rule for several heaps of take-1-2-3: \([1, 3]\) totals 4, but
  \(1 \oplus 3 \ne 0\), and it is won.
- Using the heap's Grundy value as the number of tokens to take. You need a move to a position of the target
  value, and in a subtraction game that is a search over the allowed \(s\).
- Misère play (the last mover loses) is a different game: Nim's rule changes only when every heap is at most 1.

### Follow-ups an interviewer asks next
- *Misère Nim?* Play as in normal Nim unless your move would leave only heaps of size at most 1; then leave an odd
  number of 1s.
- *Partisan games (different moves for each player)?* Sprague–Grundy no longer applies; you need Conway's theory.
- *Can you predict \(g(10^{18})\)?* Find the period of the sequence (it starts repeating once a block of
  \(\max S\) consecutive values repeats) and reduce \(n\) modulo it.
