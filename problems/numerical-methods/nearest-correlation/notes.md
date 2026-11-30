### The idea
The correlation matrices are the intersection of two convex sets: \(S\), the positive semidefinite matrices, and
\(U\), the symmetric matrices with unit diagonal. Projecting onto each set alone is easy. Projecting onto the
intersection is not, but Dykstra's alternating projection algorithm builds it out of the two easy projections, as
long as you remember and undo what each projection onto the non-affine set did last time.

### Derivation
**Projection onto \(S\).** Write \(A = Q\Lambda Q^\top\). The Frobenius norm is invariant under \(X \mapsto
Q^\top X Q\), so the problem becomes: nearest PSD matrix to the diagonal \(\Lambda\). For any PSD \(Y\),
\(\lVert Y - \Lambda\rVert_F^2 \ge \sum_i (Y_{ii} - \lambda_i)^2\) with \(Y_{ii} \ge 0\), minimised by
\(Y = \operatorname{diag}(\max(\lambda_i, 0))\). So \(P_S(A) = Q \max(\Lambda, 0) Q^\top\).

**Projection onto \(U\).** Set the diagonal to 1 (the off-diagonal entries are free).

**Dykstra (Higham's algorithm).** Start with \(Y_0 = A\), \(\Delta S_0 = 0\), and repeat

$$R_k = Y_k - \Delta S_k, \quad X_{k+1} = P_S(R_k), \quad \Delta S_{k+1} = X_{k+1} - R_k, \quad Y_{k+1} = P_U(X_{k+1}).$$

The correction \(\Delta S\) is the normal component that the last projection onto \(S\) removed; adding it back
before the next projection is what makes the limit the nearest point of \(S \cap U\) rather than an arbitrary one.
No correction is needed for \(U\) because it is an affine set. \(X_k\) and \(Y_k\) converge to the same matrix;
convergence is linear.

**Characterisation of the answer.** There is a vector \(\theta\) (the multipliers of the diagonal constraint) with
\(X^\* = P_S(A + \operatorname{Diag}\theta)\) and \(\operatorname{diag} X^\* = 1\). Solving these \(n\)
equations for \(\theta\) by Newton's method is the fast alternative (Qi and Sun's method) for large \(n\).

### Sanity checks
- For \(2 \times 2\) the answer clips the correlation to \([-1, 1]\).
- A valid correlation matrix is returned unchanged.
- The example \(\begin{pmatrix}1&1&0\\1&1&1\\0&1&1\end{pmatrix}\) gives \(0.7607\) and \(0.1573\); the result is
  singular (one eigenvalue is 0), as it must be: the nearest point of a convex set to an outside point lies on
  its boundary.

### Usual mistakes
- Clip and rescale: \(D^{-1/2} P_S(A) D^{-1/2}\) is a correlation matrix, but not the nearest one.
- Alternating projections without Dykstra's correction: converges, to the wrong matrix.
- Returning \(X_k\) (PSD, diagonal only approximately 1) or \(Y_k\) without symmetrising: pick \(Y\) and make it
  exactly symmetric with an exact unit diagonal.
- Stopping on a loose tolerance: the convergence is linear, and an early stop leaves errors of \(10^{-4}\).

### Follow-ups an interviewer asks next
- You want certain correlations kept fixed, or some assets trusted more? (A weighted Frobenius norm,
  \(\lVert W^{1/2}(X - A)W^{1/2}\rVert_F\), and Higham's weighted version of the algorithm.)
- The result is singular: can you simulate from it? (Yes, with an eigen- or pivoted-Cholesky factor; a plain
  Cholesky may fail on the zero eigenvalue. Or ask for a minimum eigenvalue \(\delta > 0\) by projecting onto
  \(\{X \succeq \delta I\}\).)
- Large \(n\)? (Each iteration needs a full eigendecomposition, \(O(n^3)\); Newton on the dual converges
  quadratically and needs far fewer.)
