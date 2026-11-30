### The idea
Count orbits by averaging fixed points (Burnside's lemma): the number of distinct necklaces is the average, over all
symmetries \(g\) of the circle, of the number of colourings that \(g\) leaves unchanged. Dividing \(k^n\) by the number of
symmetries is wrong because a symmetric colouring like 0101 has fewer distinct rotations than 4. A colouring is
fixed by \(g\) exactly when it is constant on each cycle of \(g\), so each \(g\) contributes \(k^{\#\text{cycles}(g)}\).

### Derivation
**Burnside.** Count pairs (symmetry, colouring it fixes) two ways: by colourings, an orbit of size \(|G|/|\mathrm{Stab}|\)
contributes \(|G|\) pairs in total; by symmetries, \(\sum_g \mathrm{Fix}(g)\). So \(\#\text{orbits} = \frac1{|G|}\sum_g \mathrm{Fix}(g)\).

**Rotations.** Rotation by \(r\) has \(\gcd(n, r)\) cycles. The number of \(r\) in \(0..n-1\) with \(n/\gcd(n,r) = d\) is \(\varphi(d)\):

$$N(n, k) = \frac1n\sum_{d \mid n}\varphi(d)\,k^{n/d}.$$

**Reflections.** For odd \(n\) each of the \(n\) axes passes through one bead: \((n+1)/2\) cycles. For even \(n\), \(n/2\) axes pass
through two beads (\(n/2 + 1\) cycles) and \(n/2\) through two gaps (\(n/2\) cycles). Over the \(2n\) symmetries:

$$B = \frac{N}{2} + \begin{cases}\tfrac12 k^{(n+1)/2} & n \text{ odd}\\[2pt] \tfrac14 (k+1)k^{n/2} & n \text{ even.}\end{cases}$$

**Fixed counts.** A rotation with cycles of length \(d\) fixes a colouring with counts \(c_i\) iff \(d \mid c_i\) for all \(i\), and
then it fixes \(\binom{n/d}{c_1/d, \dots, c_m/d}\) of them. With \(g = \gcd(c_i)\): \(\frac1n\sum_{d\mid g}\varphi(d)\binom{n/d}{c/d}\).

### Sanity checks
- \(n = p\) prime: \(N = (k^p - k)/p + k\), and \((k^p - k)/p\) being an integer is Fermat's little theorem.
- \(N \approx k^n/n\) for large \(n\): almost every colouring has \(n\) distinct rotations. Similarly \(B \approx k^n/(2n)\).
- Counts that are coprime (e.g. \([1, 5]\)): only the identity fixes anything, so the answer is the multinomial over \(n\).

### Usual mistakes
- \(k^n/n\): not even an integer in general.
- Treating every reflection as having \((n+1)/2\) cycles when \(n\) is even.
- Iterating over all \(r\) with \(\gcd\) is fine; iterating over divisors with \(\varphi\) is faster. Both beat enumeration, which
  dies at \(n \approx 20\).
- Forgetting that the follow-up only allows rotations whose cycle length divides every count.

### Follow-ups an interviewer asks next
- *Aperiodic necklaces (Lyndon words)?* Möbius inversion: \(\frac1n\sum_{d \mid n}\mu(d)k^{n/d}\).
- *Colourings of a cube, a grid, a tetrahedron?* The same lemma with the rotation group of that object (see the Pólya
  problem).
- *Probability a uniformly random colouring has a non-trivial rotational symmetry?* Inclusion-exclusion over the
  prime divisors of \(n\); about \(k^{n/p}/k^n\) for the smallest prime \(p\).
