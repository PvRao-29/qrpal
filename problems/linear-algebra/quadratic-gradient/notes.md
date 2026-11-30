### The idea
A quadratic form only sees the symmetric part of its matrix. \(x^\top A x\) is a scalar, so it equals its own
transpose \(x^\top A^\top x\); averaging the two gives \(x^\top S x\) with \(S = \tfrac12(A + A^\top)\).
Everything about \(f\) (gradient, Hessian, convexity, minimiser) is a statement about \(S\).

### Derivation
Move from \(x\) to \(x + h\) and collect terms:

$$f(x + h) - f(x) = h^\top A x + x^\top A h + b^\top h + h^\top A h
= \big((A + A^\top)x + b\big)^\top h + h^\top S h .$$

The part linear in \(h\) is the gradient, the quadratic part is half the Hessian:

$$\nabla f(x) = (A + A^\top)\,x + b = 2Sx + b, \qquad \nabla^2 f = A + A^\top = 2S .$$

Index version: \(x_k\) multiplies row \(k\) of \(A\) as the first factor and column \(k\) as the second, giving
\(\partial f / \partial x_k = \sum_j A_{kj}x_j + \sum_i A_{ik}x_i + b_k\).

The expansion is exact, so at a stationary point \(f(x^\star + h) = f(x^\star) + h^\top S h\). That exceeds
\(f(x^\star)\) for every \(h \ne 0\) iff \(S\) is positive definite, and then

$$x^\star = -(A + A^\top)^{-1} b = -\tfrac12\,S^{-1} b .$$

### Sanity checks
- \(n = 1\): \(f = ax^2 + bx\), \(f' = 2ax + b\), minimum at \(-b/(2a)\) when \(a > 0\).
- Symmetric \(A\): recovers the familiar \(2Ax + b\).
- Skew-symmetric \(A\): \(x^\top A x = 0\) for every \(x\); the gradient is \(b\) and the Hessian is zero.
- \(S\) singular but semidefinite: \(f\) is flat along the null direction, so it is either unbounded below
  (when \(b\) has a component along it) or minimised on a whole line. No unique minimiser either way.

### Usual mistakes
- Writing \(2Ax + b\) for a non-symmetric \(A\).
- Solving \(2Ax = -b\), or judging convexity from the eigenvalues of \(A\). The matrix
  \(\begin{pmatrix} 1 & 4 \\ 0 & 1 \end{pmatrix}\) has eigenvalues 1 and 1, yet its quadratic form is a saddle.
- Returning the stationary point without checking definiteness: it may be a saddle or a maximum.

### Follow-ups an interviewer asks next
- Derive OLS. (\(\lVert y - X\beta \rVert^2 = \beta^\top X^\top X \beta - 2 y^\top X \beta + y^\top y\); setting
  the gradient to zero gives \(X^\top X \beta = X^\top y\).)
- Ridge? (Add \(\lambda \beta^\top \beta\): \((X^\top X + \lambda I)\beta = X^\top y\), positive definite for any
  \(\lambda > 0\).)
- Weights maximising \(\mu^\top w - \tfrac{\gamma}{2} w^\top \Sigma w\)? (\(w = \tfrac{1}{\gamma}\Sigma^{-1}\mu\).)
- What does one Newton step do on a quadratic? (It lands exactly on \(x^\star\) from any starting point.)
