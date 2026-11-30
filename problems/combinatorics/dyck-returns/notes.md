### The idea
Count the paths that break the rule and subtract. A path that dips below ground first touches level \(-1\)
somewhere; reflect everything before that touch and you get an unconstrained path with a different endpoint, one
for one. For the refinements, cut the range where the statistic lives (at its returns, at its runs) and recognise
the pieces as a path-counting question you already know.

### Derivation
**Catalan.** Of the \(\binom{2n}{n}\) arrangements, the bad ones touch \(-1\). Reflecting the segment before the first
touch maps them bijectively onto paths from \(-2\) to \(0\), which have \(n+1\) D's and \(n-1\) U's:

$$C_n = \binom{2n}{n} - \binom{2n}{n+1} = \frac{1}{n+1}\binom{2n}{n}.$$

**Returns.** Cut at the returns: a range with \(k\) returns is \(k\) primitive ranges \(U\,R_i\,D\) in a row. Delete the
\(k\) returning D's. What is left, \(U R_1 U R_2 \cdots U R_k\), is a path of length \(m = 2n - k\) that ends at height
\(k\) and stays at height \(\ge 1\) after its first step. Every such path comes from exactly one range (put back a D
after the last visit to each of the levels \(1, \dots, k\)). By the ballot theorem,

$$\#\{k \text{ returns}\} = \frac{k}{2n-k}\binom{2n-k}{n}.$$

**Peaks.** A range with \(k\) peaks is \(U^{a_1}D^{b_1}\cdots U^{a_k}D^{b_k}\) with non-empty runs. The partial sums
\(A_j\), \(B_j\) (\(j < k\)) form two \((k-1)\)-subsets of \(\{1, \dots, n-1\}\), and the path is valid iff \(B_j \le A_j\) for
every \(j\). Counting dominated pairs is counting two non-crossing lattice paths, a \(2 \times 2\) determinant:

$$N(n, k) = \binom{n-1}{k-1}^2 - \binom{n-1}{k}\binom{n-1}{k-2} = \frac1n\binom{n}{k}\binom{n}{k-1}.$$

### Sanity checks
- \(C_0, \dots, C_6 = 1, 1, 2, 5, 14, 42, 132\). One return means \(U\,R\,D\) with \(R\) any range of size \(n-1\): \(C_{n-1}\).
- \(n\) returns: only \(UDUD\cdots UD\). One peak: only \(U^nD^n\).
- The return counts and the peak counts each sum to \(C_n\); the peak counts are symmetric under \(k \to n + 1 - k\).
- \(C_n \approx 4^n / (n^{3/2}\sqrt\pi)\): a fraction of about \(1/n\) of all balanced arrangements stays non-negative.

### Usual mistakes
- Reflecting about level 0 instead of level \(-1\): touching ground is allowed, dipping below it is not.
- Counting the starting point as a return.
- Building a table over (position, height, returns): correct, but \(O(n^3)\) big-integer additions at \(n = 3000\).
- Dividing before multiplying, or in floats: \(k\binom{m}{n}/m\) is an integer only after the multiplication.

### Follow-ups an interviewer asks next
- *Expected number of returns of a uniformly random range?* \(3n/(n+2)\), just under 3.
- *Paths that stay strictly above ground except at the ends?* Primitive ranges: \(C_{n-1}\).
- *Balanced bracket strings of length \(2n\) with maximum nesting depth \(\le 2\)?* \(2^{n-1}\): cut at the returns
  again.
- *How many binary trees with \(n\) nodes?* \(C_n\), by the same first-return decomposition.
