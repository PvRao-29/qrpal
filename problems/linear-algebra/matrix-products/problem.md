---
title: Matrix Products and Traces
difficulty: Easy
order: 2
minutes: 10
tags: matrix product, trace, quadratic form
refs: Kolter & Do, Linear Algebra Review, §2.2 (matrix-vector products), §2.3 (matrix-matrix products), §3.2 (the transpose), §3.4 (the trace), §3.11 (quadratic forms)
---
A matrix is a list of rows. If \(A\) is \(m \times n\) and \(B\) is \(n \times p\), their product \(AB\) is the
\(m \times p\) matrix whose \((i, j)\) entry is the dot product of row \(i\) of \(A\) with column \(j\) of \(B\):

$$(AB)_{ij} = \sum_{k=1}^{n} A_{ik} B_{kj} .$$

The product only exists when the number of columns of \(A\) equals the number of rows of \(B\). The
**transpose** \(A^\top\) swaps rows and columns, and the **trace** of a square matrix is the sum of its diagonal.

```
matmul(A: list, B: list) -> list     # the product AB as a list of rows; None if the shapes do not fit
transpose(A: list) -> list           # an m x n matrix becomes n x m
trace(A: list) -> float              # A is square
```

### Example
```
matmul([[1, 2], [3, 4]], [[5, 6], [7, 8]])   -> [[19, 22], [43, 50]]
matmul([[5, 6], [7, 8]], [[1, 2], [3, 4]])   -> [[23, 34], [31, 46]]     # the order matters
matmul([[1, 2]], [[3], [4]])                 -> [[11]]                   # row times column: a dot product
matmul([[1], [2]], [[3, 4]])                 -> [[3, 4], [6, 8]]         # column times row: an outer product
matmul([[1, 2], [3, 4]], [[1, 2, 3]])        -> None                     # 2 columns against 1 row
transpose([[1, 2, 3], [4, 5, 6]])            -> [[1, 4], [2, 5], [3, 6]]
trace([[19, 22], [43, 50]])                  -> 69
```

### Follow-up: two numbers you should never build a matrix for
```
trace_of_product(A: list, B: list) -> float     # tr(AB), for an m x n matrix A and an n x m matrix B
quadratic_form(A: list, x: list) -> float       # x' A x, for an n x n matrix A and a vector x of length n
```

```
trace_of_product([[1, 2], [3, 4]], [[5, 6], [7, 8]])   -> 69
quadratic_form([[2, 1], [1, 3]], [1, -1])              -> 3       # 2 - 1 - 1 + 3
```

`trace_of_product` must not form \(AB\): that costs \(m^2 n\) multiplications to produce \(m^2\) numbers, of which
you want only the \(m\) on the diagonal. Derive a formula that uses each entry of \(A\) once, \(mn\)
multiplications in total. The tests cannot see how you computed the answer, but the **Complexity** view can: it
times `trace_of_product` on \(n \times n\) matrices, where the direct sum is \(O(n^2)\) and the product is
\(O(n^3)\). Likewise `quadratic_form` should not allocate anything bigger than a vector.

### Constraints and conventions
- Matrices are non-empty and rectangular, with between 1 and 60 rows and columns. A vector that takes part in
  a matrix product is written as a matrix: `[[3], [4]]` is a column and `[[3, 4]]` is a row.
- `trace` is only called on square matrices, `trace_of_product` only on an \(m \times n\) and an \(n \times m\)
  matrix, and `quadratic_form` only on a square matrix and a vector of matching length. \(A\) need not be
  symmetric.
- Entries are integers or short decimals. Numbers are checked to a relative tolerance of \(10^{-9}\) (absolute
  \(10^{-9}\) near zero); integers or floats are both accepted.

### What the interviewer is probing
- Do you see a matrix product as rows against columns, and know at once which shapes fit and what shape comes
  out?
- Do you know what does and does not carry over from ordinary multiplication (\(AB \ne BA\), but
  \(\operatorname{tr}(AB) = \operatorname{tr}(BA)\))?
- Do you avoid forming a matrix when all you need is one number computed from it?
