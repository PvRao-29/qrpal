### The idea
Three tools do all the work. **Symmetry**: reversing, complementing (\(v \mapsto n + 1 - v\)) or inverting a permutation maps the
avoiders of a pattern to the avoiders of its image, so the six patterns of length 3 collapse to two cases.
**Decomposition at the maximum**: for 132, the position of \(n\) splits the permutation into two independent avoiders,
which is the Catalan recursion. **Robinson–Schensted**: avoiding \(12\cdots k\) means the longest increasing subsequence
is below \(k\), and RSK turns that into a statement about the first row of a tableau shape.

### Derivation
**132 and friends.** In a 132-avoider, every entry left of \(n\) exceeds every entry right of it (otherwise small, \(n\),
middle is a 132). Both sides are 132-avoiders, so \(c_n = \sum_k c_k c_{n-1-k}\): Catalan. Reverse/complement give 231,
213, 312.

**123 and 321.** Not related to 132 by the symmetries, but also Catalan: a 123-avoider is the union of two decreasing
sequences (its left-to-right minima and the rest), and the positions and values of the minima determine it; that data
is a Dyck path. Or: LIS \(\le 2\), and by RSK the count is \(\sum_{\lambda_1 \le 2}(f^\lambda)^2 = C_n\).

**Pairs (Simion–Schmidt).** \(\{123, 321\}\): Erdős–Szekeres says any sequence of length \((r-1)(s-1) + 1\) has an increasing
subsequence of length \(r\) or a decreasing one of length \(s\); with \(r = s = 3\), every permutation of 5 or more contains one,
so 0 for \(n \ge 5\). \(\{123, 231\}\) and its symmetric images: \(\binom n2 + 1\). All other pairs: \(2^{n-1}\) (for example \(\{132, 231\}\):
\(n\) must sit at one end, since \(a\,n\,b\) is a 132 if \(a < b\) and a 231 if \(a > b\); two choices at every size).

**1234.** RSK is a bijection \(\sigma \mapsto (P, Q)\), standard tableaux of the same shape \(\lambda\), with \(\lambda_1\) = LIS\((\sigma)\). So

$$\#\{\sigma \text{ avoiding } 1234\} = \sum_{\lambda \vdash n,\ \lambda_1 \le 3}(f^\lambda)^2,$$

with \(f^\lambda\) from the hook length formula, over the \(O(n^2)\) shapes \((3^a2^b1^c)\). (Gessel found a closed form as a single
sum; the tableau sum is easier to derive.)

### Sanity checks
- Length 3: 1, 1, 2, 5, 14, 42. 1234: 1, 1, 2, 6, 23, 103, 513, 2761.
- Growth rates: \(4^n\) for length 3, \(9^n\) for 1234 (in general \((k-1)^{2n}\) for \(12\cdots k\)).
- \(\sum_\lambda (f^\lambda)^2 = n!\): dropping the constraint on \(\lambda_1\) recovers every permutation.

### Usual mistakes
- Assuming all patterns of the same length are equally avoided: true for length 3, false for length 4 (1342, 1234
  and 1324 give three different sequences).
- Treating "avoid 123" as "no three consecutive increasing entries": patterns need not be contiguous.
- Applying the hook length formula to the wrong shapes: \(\lambda_1 \le 3\) means at most three columns, so the conjugate has at
  most three rows.

### Follow-ups an interviewer asks next
- *Expected length of the longest increasing subsequence of a random permutation?* About \(2\sqrt n\) (Vershik–Kerov,
  Logan–Shepp), with Tracy–Widom fluctuations of order \(n^{1/6}\).
- *Probability a random permutation of 10 avoids 123?* \(C_{10}/10! = 16796/3628800 \approx 0.0046\).
- *How do you test whether a given permutation contains 1234?* Patience sorting: LIS in \(O(n \log n)\).
