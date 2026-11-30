### The idea
After the first removal you are looking at the same game on a circle of \(n - 1\) people, only with the labels
shifted. Undo the shift and you have a recursion of one line. For \(k = 2\), a whole lap around the circle halves it
in a predictable way, and the recursion becomes a statement about binary digits.

### Derivation
Use 0-indexed positions, counting from position 0. The first to leave is at \((k-1) \bmod n\). Re-label the
\(n - 1\) people left starting from the next one: new label \(x\) is old label \((x + k) \bmod n\). The survivor of the
big circle is the survivor of the small one, translated:

$$J(1) = 0, \qquad J(n) = \big(J(n-1) + k\big) \bmod n, \qquad \text{answer} = J(n) + 1.$$

The \(m\)-th to leave obeys the same shift: in a circle of \(n - m + 1\) people it is the first to leave, at
\((k - 1) \bmod (n - m + 1)\); then apply \(x \mapsto (x + k) \bmod s\) for \(s = n - m + 2, \dots, n\).

**\(k = 2\).** With \(2m\) people, one lap removes all the even labels and returns to person 1 with \(m\) people at labels
\(1, 3, 5, \dots\): \(J(2m) = 2J(m) - 1\). With \(2m + 1\), the lap also removes person 1 and restarts at 3:
\(J(2m+1) = 2J(m) + 1\). By induction, for \(n = 2^a + l\) with \(0 \le l < 2^a\),

$$J(n) = 2l + 1,$$

i.e. move the leading 1 of \(n\) in binary to the end.

### Sanity checks
- \(n = 2^a\), \(k = 2\): person 1 survives (each lap removes exactly half and restarts at 1).
- \(n = 2^a - 1\): the last person survives.
- \(k = 1\): people leave in order and person \(n\) survives; the recursion gives \(J(n) = n - 1\).
- Flavius Josephus's 41 people with \(k = 3\): position 31.

### Usual mistakes
- Mixing 0- and 1-indexing in the recursion: \(J(n) = (J(n-1) + k) \bmod n\) is for 0-indexed labels only.
- Simulating with `list.pop(i)`: correct but quadratic; at \(10^6\) people it is far too slow.
- Using floating-point `log2` for the leading power of two at \(10^{18}\); use the bit length.

### Follow-ups an interviewer asks next
- *General \(k\) with \(n = 10^{18}\)?* Remove a whole lap at once (\(\lfloor n/k \rfloor\) people), recurse on the smaller circle and map
  back: \(O(k \log n)\) steps.
- *Where should you stand to be the second-to-last?* `kth_eliminated(n, k, n - 1)`.
- *Which \(k\) makes person 1 survive for a given \(n\)?* Search over \(k\) with the \(O(n)\) recursion, or reason
  modulo the lcm of the circle sizes.
