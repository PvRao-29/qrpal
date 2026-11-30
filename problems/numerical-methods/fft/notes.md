### The idea
Split the sum into even and odd indices. Each half is itself a DFT of length \(n/2\), and the two halves combine
with one multiplication per output by a root of unity. Recursing gives \(\log_2 n\) levels of \(n\) operations
each.

### Derivation
With \(w = e^{-2\pi i/n}\), \(E_k = \sum_m x_{2m} w^{2mk}\) and \(O_k = \sum_m x_{2m+1} w^{2mk}\) (DFTs of length
\(n/2\), since \(w^2\) is an \((n/2)\)-th root of unity):

$$X_k = E_k + w^k O_k, \qquad X_{k + n/2} = E_k - w^k O_k \qquad (0 \le k < n/2),$$

because \(w^{n/2} = -1\). Cost \(T(n) = 2T(n/2) + O(n) = O(n \log n)\).

**Iterative version.** The recursion's leaves are the inputs in **bit-reversed** order (index \(6 = 110_2\) of 8
ends up at \(011_2 = 3\)). Permute once, then for block sizes \(2, 4, \dots, n\) apply the butterflies
\((a, b) \to (a + w^k b,\; a - w^k b)\) in place.

**Twiddles.** Compute \(w^k = \cos(2\pi k/s) - i \sin(2\pi k/s)\) directly for each block size \(s\). Building them
by \(w^{k+1} = w^k \cdot w\) adds a rounding error per step, so the last twiddle is off by about \(k u\).

**Convolution.** \(\mathcal F(a * b) = \mathcal F(a)\,\mathcal F(b)\) for cyclic convolution; zero-padding both
sequences to \(N \ge \text{len}(a) + \text{len}(b) - 1\) makes cyclic equal to linear. The inverse transform is
the conjugate of the forward transform of the conjugate, divided by \(N\). Round at the end: the error is about
\(u \log N\) times \(\lVert a\rVert \lVert b\rVert\), comfortably below \(\tfrac12\) here (results up to
\(1.6 \times 10^{10}\)), but not for, say, \(10^6\)-sized coefficients and a million terms.

### Sanity checks
- \(X_0 = \sum x_j\). A unit impulse transforms to all ones, a constant to a single spike.
- Parseval: \(\sum |X_k|^2 = n \sum |x_j|^2\).
- A real input has \(X_{n-k} = \overline{X_k}\): half the output is redundant (real FFTs exploit it).
- \(n = 65536\): \(\approx 10^6\) butterflies against \(4.3 \times 10^9\) terms of the direct sum.

### Usual mistakes
- The sign convention: \(e^{-2\pi i jk/n}\) forward, \(+\) inverse (and the \(1/n\) on the inverse).
- Forgetting to zero-pad, which gives the cyclic convolution (the tail wraps around onto the start).
- Truncating instead of rounding the convolution (\(14.9999999\) becomes 14).
- Slicing lists at every level of a recursion: still \(O(n \log n)\) but with a large constant.

### Follow-ups an interviewer asks next
- \(n\) not a power of two? (Pad with zeros if you only need a convolution; otherwise mixed-radix FFTs or
  Bluestein's algorithm, which writes any DFT as a convolution.)
- The distribution of the sum of 100 independent discrete P&Ls? (Transform each probability vector, multiply,
  transform back: one FFT pass instead of 99 convolutions.)
- Option pricing with characteristic functions? (Transform methods price a whole grid of strikes with one FFT of a
  damped characteristic function.)
