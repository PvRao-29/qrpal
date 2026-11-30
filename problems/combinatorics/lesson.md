## Why this matters
Most probability questions you meet in an interview are a count divided by a count: favourable orderings over all
orderings, good paths over all paths. Combinatorics is the toolkit for the numerator when listing is hopeless. It
also turns up in research directly: exact null distributions of rank statistics (inversions are Kendall's tau),
run and trend tests (descents, increasing subsequences), stratified allocation, and every "compute this mod a prime"
question that hides a huge count.

## From zero

**Product and sum rules.** Independent choices multiply; disjoint cases add. Ordered selections of \(k\) from \(n\):
\(n(n-1)\cdots(n-k+1)\). Divide by \(k!\) to forget the order: \(\binom nk\). Stars and bars: ordered sums of \(r\) non-negative
parts equal to \(t\) number \(\binom{t+r-1}{r-1}\) (arrange \(t\) stars and \(r - 1\) bars).

**Bijections.** Two sets have the same size if you can pair them off. Balanced bracket strings, paths that stay
above ground, and binary trees are all counted by the Catalan numbers \(1, 1, 2, 5, 14, 42, \dots\) because each can be
cut at its first "return" into two smaller objects of the same kind: \(C_{n+1} = \sum_k C_kC_{n-k}\).

**Reflection.** To count paths that never touch a line, count those that do and subtract. Reflect a bad path up to
its first touch: it becomes a path from the mirror image of the start, and the map is reversible. Example: \(\pm1\)
walks of 4 steps from 0 to 0 that touch \(+1\): mirror the start to \(+2\), so they number the walks from 2 to 0, which
need one up and three downs: \(\binom41 = 4\). Of the \(\binom42 = 6\) walks, \(6 - 4 = 2\) never go above 0.

**Inclusion-exclusion.** To count objects avoiding all of the "bad" properties \(A_1, \dots, A_m\), sum
\((-1)^{|S|}\,|\bigcap_{i\in S}A_i|\) over all sets \(S\) of properties. It is useful when the intersections are easy to count
(and often depend only on \(|S|\)). Derangements are the classic case: \(n!\sum_k (-1)^k/k!\).

**Symmetry: Burnside's lemma.** When objects related by a symmetry count as the same (rotated necklaces, a cube
turned in the hand), the number of distinct ones is the *average* number of colourings left unchanged by a
symmetry. A symmetry permutes the positions in cycles, and it fixes exactly the colourings that are constant on
each cycle. Two-colourings of the faces of a tetrahedron up to rotation: the identity fixes \(2^4 = 16\); each of the
8 rotations about a vertex axis cycles three faces and fixes one (2 cycles: 4 colourings); each of the 3 half-turns
about an axis through opposite edges swaps two pairs of faces (4 colourings): \((16 + 8 \cdot 4 + 3 \cdot 4)/12 = 5\).

**Recurrences and matrix powers.** Classify an object of size \(n\) by how it ends and you get a recurrence in smaller
sizes. A linear recurrence of fixed order \(r\) is a vector of the last \(r\) values multiplied by a companion matrix,
so the \(n\)-th term costs \(O(r^3\log n)\) by repeated squaring.

**Generating functions.** Encode a sequence as \(\sum a_nx^n\). Independent choices multiply: picking any number of
items of weight \(w\) contributes \(1 + x^w + x^{2w} + \dots = 1/(1 - x^w)\). For labelled structures use exponential
generating functions \(\sum a_nx^n/n!\): if a structure is a set of labelled "connected" pieces, its EGF is the
exponential of the pieces' EGF.

**Permutation statistics.** Build a random permutation by inserting \(1, 2, \dots, n\) one at a time, or by placing
positions one at a time. Each step changes a statistic (cycles, records, inversions, descents) in a simple way,
often independently of the past, which gives both the exact distribution (a product of small polynomials) and the
mean and variance (a sum of independent pieces).

## The moves
1. **Count the complement or the bad set.** Reflection, inclusion-exclusion, "all minus disconnected".
2. **Cut at a canonical place.** The first return, the position of the largest value, the component containing
   vertex 1, the last column. A canonical cut makes the decomposition unique, so counts multiply.
3. **Find a bijection to something you can count.** Codes for trees, paths for ballots, tableaux for increasing
   subsequences.
4. **Average over symmetries** (Burnside) instead of dividing by the size of the group.
5. **Write the generating function, then compute coefficients with a DP.** Multiplying by \(1/(1 - x^c)\) is a one-line
   loop; multiplying by \(1 - x^m\) is another.
6. **Turn a recurrence into a matrix power** when \(n\) is astronomically large, and work modulo the prime you are given.
7. **Mind the arithmetic.** Alternating sums need exact integers; probabilities that are sums of positive terms are
   safe in floating point; huge binomials mod \(p\) need factorial tables, or digit-by-digit tricks when \(n \ge p\).

## Worked example
*How many binary strings of length \(n\) contain no two consecutive 1s? What fraction of strings of length 50 is that,
and how would you get the count modulo \(10^9 + 7\) for \(n = 10^{18}\)?*

**Cut at the end.** A good string ends in 0 or in 1. If it ends in 0, the first \(n - 1\) characters are any good string.
If it ends in 1, the character before must be 0, and the first \(n - 2\) characters are any good string. So
\(a_n = a_{n-1} + a_{n-2}\), with \(a_0 = 1\) (the empty string) and \(a_1 = 2\). The sequence runs 1, 2, 3, 5, 8, 13: Fibonacci,
shifted (\(a_n = F_{n+2}\)).

**Check by hand.** \(n = 3\): 000, 001, 010, 100, 101 is five. Good.

**The fraction.** \(a_{50} = F_{52} = 32{,}951{,}280{,}099\), and \(2^{50} \approx 1.126 \times 10^{15}\), so about \(2.9 \times 10^{-5}\). Since
\(a_n \approx \varphi^{n+2}/\sqrt5\) with \(\varphi \approx 1.618\), the fraction decays like \((\varphi/2)^n\): even "no two 1s in a row" is a strong
constraint for long strings.

**Huge \(n\).** \((a_n, a_{n-1})^\top = M(a_{n-1}, a_{n-2})^\top\) with \(M = \begin{pmatrix}1&1\\1&0\end{pmatrix}\), so \((a_n, a_{n-1})^\top = M^{n-1}(a_1, a_0)^\top\). Square \(M\)
about 60 times, multiplying in the powers that match the bits of \(n - 1\), reducing every entry mod \(10^9 + 7\).

**Sanity check with a generating function.** \(A(x) = \sum a_nx^n\) satisfies \(A = 1 + 2x + x(A - 1) + x^2A\), so
\(A = (1 + x)/(1 - x - x^2)\): the denominator is the recurrence, the numerator the starting values.

## Common traps
- **Ordered versus unordered.** Compositions (\(1 + 2 \ne 2 + 1\)) versus partitions; labelled boxes versus unlabelled
  groups (a factor \(k!\)); sequences of coins versus multisets of coins (the loop order of the DP).
- **Off-by-one in reflections.** "Never touch" and "never cross" differ by one level. Test on a 2 x 2 grid.
- **Dividing by the group size.** \(k^n/n\) is not the number of necklaces; symmetric colourings have smaller orbits.
- **Floating-point inclusion-exclusion.** The terms can be \(10^{60}\) times the answer. Use exact integers, or a method
  with only positive terms.
- **Assuming independence.** Descent indicators of neighbouring positions are negatively correlated; pair indicators
  of inversions sharing an element are correlated.
- **Guessing from three terms.** Many sequences start 1, 2, 5. Prove the recurrence from a decomposition.

## Reading plan
1. This repo's **math-toolkit** lesson and its counting problems (binomials, stars and bars, derangements) and the
   **probability** lesson (complements, inclusion-exclusion) if any of the "From zero" section felt new.
2. Bester, *An Interview Primer for Quantitative Finance*, Appendix A.1 (start with the simplest case) and A.3
   (recursion): the habit of writing \(p_n\) in terms of \(p_{n-1}\), which most problems here start from.
3. The MIT *Quant Bible*, §1.2, lists further reading for this topic: MIT's 18.211 (Combinatorics) and the Art of
   Problem Solving books *Intro to Counting and Probability* and *Intermediate Counting and Probability*.
4. Then work this topic's problems in order: reflection and Catalan objects first, then inclusion-exclusion,
   symmetry, generating functions, permutation statistics, and the three challenge problems.
