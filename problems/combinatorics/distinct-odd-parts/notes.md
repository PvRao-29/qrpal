### The idea
Every partition count is a coefficient of an infinite product: choosing how many times part \(k\) appears is choosing a
term of \(1 + x^k + x^{2k} + \dots\) (any number of times) or of \(1 + x^k\) (at most once). Identities between products
become identities between counts, and Euler's pentagonal theorem gives a sparse inverse of the partition
product, which is what makes \(n = 10^4\) cheap.

### Derivation
**Euler's identity.**

$$\prod_{k \ge 1}(1 + x^k) = \prod_{k\ge1}\frac{1 - x^{2k}}{1 - x^k} = \prod_{m \text{ odd}}\frac{1}{1 - x^m},$$

since every even factor \(1 - x^{2k}\) on top cancels the matching one below. The left side counts distinct parts,
the right side odd parts. (Bijection: split each even part \(2^a m\) into \(2^a\) copies of the odd number \(m\); merge
copies back by binary expansion.)

**Pentagonal recurrence.** \(\prod(1 - x^k) = \sum_{j \in \mathbb Z}(-1)^j x^{g_j}\) with \(g_j = j(3j-1)/2\) (0, 1, 2, 5, 7, 12, 15, ...).
Since this times \(\sum p(n)x^n\) is 1,

$$p(n) = p(n-1) + p(n-2) - p(n-5) - p(n-7) + p(n-12) + p(n-15) - \cdots,$$

signs in pairs \(++--\). Only \(\approx 2\sqrt{2n/3}\) terms per \(n\): \(O(n^{1.5})\) overall.

**Distinct parts fast.** \(\prod(1 + x^k) = P(x)\prod(1 - x^{2k})\), so \(q(n) = \sum_j (-1)^j p(n - 2g_j)\). Alternatively, by
number of parts: \(q(n, k) = q(n - k, k) + q(n - k, k - 1)\) (subtract 1 from every part; the part 1 either disappears or
not), with \(k \le \sqrt{2n}\).

**Exactly \(k\) distinct parts.** Subtract \(k - 1, k - 2, \dots, 0\) from the parts in decreasing order: a bijection with
partitions of \(n - \binom{k+1}{2}\) into at most \(k\) parts.

### Sanity checks
- \(p(1..10) = 1, 2, 3, 5, 7, 11, 15, 22, 30, 42\); \(p(100) = 190{,}569{,}292\); \(q(100) = 444{,}793\).
- Hardy–Ramanujan: \(p(n) \approx e^{\pi\sqrt{2n/3}}/(4n\sqrt3)\), so \(p(10^4)\) has 107 digits.
- \(q(n) \le p(n)\), and \(q(n)\) grows like \(e^{\pi\sqrt{n/3}}\): the exponent is \(1/\sqrt2\) of \(p\)'s.

### Usual mistakes
- Counting compositions (ordered sums, \(2^{n-1}\)) instead of partitions.
- The coin DP with every part \(1..n\): correct for \(p(n)\) but \(O(n^2)\) big-integer additions.
- Getting the pentagonal sign pattern wrong (\(+, +, -, -\) by pairs, not alternating).
- For distinct parts, looping the 0/1 knapsack in the ascending direction, which allows repeats.

### Follow-ups an interviewer asks next
- *Partitions into parts that are not multiples of \(d\) versus partitions with no part repeated \(d\) or more times?*
  Equal, by the same cancellation with \((1 - x^{dk})/(1 - x^k)\) (Glaisher).
- *Self-conjugate partitions?* Equal to partitions into distinct odd parts (fold the Ferrers diagram along its hooks).
- *Number of partitions of \(n\) with at most \(k\) parts versus with largest part at most \(k\)?* Equal by conjugation
  (transpose the Ferrers diagram).
