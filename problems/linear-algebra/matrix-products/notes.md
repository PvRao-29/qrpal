### The idea
A matrix product is a table of dot products: entry \((i, j)\) of \(AB\) is row \(i\) of \(A\) against column
\(j\) of \(B\). Everything else here is bookkeeping about which entries you actually need. For a trace you need
only the diagonal of the product; for a quadratic form you need a single number.

### Derivation
**Product.** \((AB)_{ij} = \sum_k A_{ik}B_{kj}\). Read by columns, column \(j\) of \(AB\) is \(A\) times column
\(j\) of \(B\): a combination of the columns of \(A\). That is why applying \(B\) and then \(A\) to a vector is
the same as applying \(AB\).

**Transpose of a product.** \(\big((AB)^\top\big)_{ij} = (AB)_{ji} = \sum_k A_{jk}B_{ki} = (B^\top A^\top)_{ij}\),
so \((AB)^\top = B^\top A^\top\): the order reverses.

**Trace of a product.** Put \(j = i\) in the product formula and add up:

$$\operatorname{tr}(AB) = \sum_{i=1}^{m}\sum_{k=1}^{n} A_{ik}\,B_{ki} .$$

Every entry of \(A\) meets the mirrored entry of \(B\) exactly once: \(mn\) multiplications. Summing in the
other order gives \(\sum_k (BA)_{kk}\), so \(\operatorname{tr}(AB) = \operatorname{tr}(BA)\) even when \(AB\) is
\(2 \times 2\) and \(BA\) is \(3 \times 3\).

**Quadratic form.** \(x^\top A x = \sum_i x_i (Ax)_i = \sum_{i,j} A_{ij}\,x_i x_j\). With \(A = \Sigma\) a
covariance matrix and \(x = w\) portfolio weights, this is the portfolio variance.

### Sanity checks
- Shapes: \((m \times n)(n \times p) = m \times p\). The inner sizes must agree and then disappear.
- \(\operatorname{tr}(A^\top A) = \sum_{i,j} A_{ij}^2\), the squared Frobenius norm.
- \(x^\top A x = \operatorname{tr}(A\,xx^\top)\): a quadratic form is itself a trace of a product.
- For \(n = 480\) the direct trace takes 230,400 multiplications; forming the product first takes 110 million.

### Usual mistakes
- Multiplying entry by entry. That is a different (Hadamard) product.
- \(\operatorname{tr}(AB) = \operatorname{tr}(A)\operatorname{tr}(B)\). False: with \(A = B = I_2\) the left
  side is 2 and the right side is 4.
- Summing \(A_{ij}B_{ij}\) instead of \(A_{ij}B_{ji}\). That is \(\operatorname{tr}(AB^\top)\), and it only
  agrees when \(B\) is symmetric.
- Reading "cyclic" as "any order": \(\operatorname{tr}(ABC) = \operatorname{tr}(BCA) = \operatorname{tr}(CAB)\),
  but \(\operatorname{tr}(ACB)\) is in general different.

### Follow-ups an interviewer asks next
- Cheapest way to compute \(ABx\) for \(n \times n\) matrices? (\(A(Bx)\): two matrix-vector products,
  \(O(n^2)\), instead of forming \(AB\) at \(O(n^3)\).)
- \(E[x^\top A x]\) for a random \(x\) with mean \(\mu\) and covariance \(\Sigma\)? (Write it as
  \(\operatorname{tr}(A\,xx^\top)\) and take expectations inside:
  \(\operatorname{tr}(A\Sigma) + \mu^\top A \mu\).)
- Is the product of two symmetric matrices symmetric? (Only if they commute:
  \((AB)^\top = BA\).)
- Why does \(x^\top A x\) ignore the antisymmetric part of \(A\)? (It equals its own transpose
  \(x^\top A^\top x\), so only \(\tfrac12(A + A^\top)\) contributes.)
