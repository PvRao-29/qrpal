### The idea
Mirroring the digits of \(n\) turns the slowest-changing digit of the index into the most significant digit of
the point. Consecutive indices differ in their last digit, so consecutive points land in different halves (base 2),
then different quarters, and so on: the first \(b^k\) points are exactly the grid \(\{j/b^k\}\) in some order.

### Derivation
**Radical inverse.** If \(n = \sum_k d_k b^k\), then \(\varphi_b(n) = \sum_k d_k b^{-k-1}\). Build the mirrored
digits as an integer \(m\) over \(b^K\) (\(K\) digits) and divide once: \(m / b^K\) is then the correctly rounded
value.

**Discrepancy.** For sorted points \(x_{(1)} \le \dots \le x_{(N)}\), the count \(\#\{x_i < t\}\) is constant between
points, so \(|A(t)/N - t|\) is linear there and its supremum is approached at the points. Just below \(x_{(i)}\) the
count is \(i - 1\); just above it, \(i\):

$$D^\*_N = \max_i \max\!\left(x_{(i)} - \frac{i - 1}{N},\; \frac{i}{N} - x_{(i)}\right) = \frac{1}{2N} + \max_i
\left|x_{(i)} - \frac{2i - 1}{2N}\right|.$$

Ties are handled by the same formula with the sorted list (the inner points of a tie contribute nothing larger).

**Why it matters.** The Koksma–Hlawka inequality bounds the integration error by the discrepancy times the
variation of the integrand. For Halton points, \(D^\*_N = O((\log N)^d / N)\), against the \(1/\sqrt N\) of random
points.

**Correlation of large bases.** For \(i < b_1 < b_2\), \(\varphi_{b}(i) = i/b\): the points \((i/47, i/53)\)
lie exactly on a line. Only after many multiples of the base does the pattern break up; scrambled Halton (random
digit permutations) or a leaped sequence fixes it.

### Sanity checks
- One point at \(\tfrac12\): \(D^\* = \tfrac12\); the best single point. The best \(N\) points are the midpoints
  \((2i - 1)/2N\), with \(D^\* = 1/2N\).
- The first 15 van der Corput points in base 2 are \(\{1/16, \dots, 15/16\}\): \(D^\* = 1/16\).
- Random points have \(D^\* \approx 0.87/\sqrt N\) typically: about 0.05 for \(N = 300\), against 0.0098 for the
  first 300 van der Corput points in base 2 or 3.

### Usual mistakes
- Comparing \(x_{(i)}\) with \(i/N\) only, which misses the jump just before each point (`[0.9]` has
  discrepancy 0.9, not 0.1).
- Starting Halton at \(i = 0\), which puts the first point at the origin (a corner case for many integrands,
  such as \(\Phi^{-1}(u)\)).
- Using non-prime or repeated bases (2 and 4 produce points on a few lines).
- Accumulating the digits as floats from the most significant end and losing the last bit.

### Follow-ups an interviewer asks next
- Error estimate for QMC? (There is none from one sequence; randomise it: random shifts or scrambles give
  independent replicates whose spread estimates the error.)
- Sobol' versus Halton? (Sobol' uses base 2 in every coordinate with direction numbers; better uniformity in high
  dimension and the standard choice in finance.)
- Does QMC help at 1000 dimensions? (Only if the integrand's effective dimension is low: put the important
  directions, e.g. the Brownian bridge's first steps, in the first coordinates.)
