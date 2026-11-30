---
title: Cleaning a Correlation Matrix
difficulty: Medium
order: 5
minutes: 25
tags: eigenvalue clipping, marchenko-pastur, correlation matrix, eigenvalues
refs: Laloux, Cizeau, Bouchaud and Potters, "Noise dressing of financial correlation matrices", Phys. Rev. Lett. 83 (1999); Max Dama on Automated Trading, §6.2 (cleaning a sample covariance through its eigenvalues)
---
A sample correlation matrix \(C\) of \(N\) assets from \(T\) days carries real structure in a few large
eigenvalues and noise in the rest. For standardised variables with no structure at all, the sample eigenvalues
fill the Marchenko–Pastur band, whose upper edge is

$$\lambda_+ = \Big(1 + \sqrt{N/T}\Big)^2 .$$

An eigenvalue above \(\lambda_+\) is evidence of a factor; the rest are treated as noise. **Clipping** keeps the
signal and flattens the noise:

1. Decompose \(C = \sum_i \lambda_i\, q_i q_i^\top\) with orthonormal \(q_i\).
2. Signal: the eigenvalues with \(\lambda_i > \lambda_+\). Noise: those with \(\lambda_i \le \lambda_+\).
3. Replace every noise eigenvalue by \(\bar\lambda\), the **average of the noise eigenvalues**, and rebuild:
   \(B = \sum_{\text{signal}} \lambda_i q_i q_i^\top + \bar\lambda \sum_{\text{noise}} q_i q_i^\top\).
4. Rescale to a unit diagonal: \(R_{ij} = B_{ij}/\sqrt{B_{ii}B_{jj}}\). Return \(R\).

```
signal_count(C: list, n_obs: int) -> int     # how many eigenvalues exceed the edge
clip_correlation(C: list, n_obs: int) -> list
```

Eigenvectors are defined only up to sign, and inside a repeated eigenvalue only up to a choice of basis. \(B\)
does not depend on either choice. Say why; it is also the key to computing it robustly.

### Example
```
C = [[1, 0.5, 0.5, 0.5], [0.5, 1, 0.5, 0.5], [0.5, 0.5, 1, 0.5], [0.5, 0.5, 0.5, 1]]
signal_count(C, 100)       -> 1             # eigenvalues 2.5, 0.5, 0.5, 0.5; edge 1.44
clip_correlation(C, 100)   -> C             # the noise eigenvalues are already equal

C = [[1, 0.1, 0.1, 0.1], [0.1, 1, 0.1, 0.1], [0.1, 0.1, 1, 0.1], [0.1, 0.1, 0.1, 1]]
signal_count(C, 10)        -> 0             # 1.3 is below the edge 2.66 for 10 days
clip_correlation(C, 10)    -> the 4 x 4 identity
```

Two blocks, assets 1 to 4 at correlation 0.6 and assets 5 to 7 at 0.2, asset 8 alone, \(T = 50\): only the
first block's eigenvalue 2.8 clears the edge 1.96. The noise eigenvalues 0.4 (three times), 1.4, 0.8 (twice) and
1 average to 0.7429, the second block's correlations vanish, and the first block's become 0.4091.

### Follow-up: the market mode
The largest eigenvalue of an equity correlation matrix (the market) takes a share \(\lambda_{\max}/N\) of the
total variance, so the noise has variance \(1 - \lambda_{\max}/N\) rather than 1, and the edge should be
\((1 - \lambda_{\max}/N)(1 + \sqrt{N/T})^2\). Clip with that edge instead. If no eigenvalue is at or below the
lowered edge, there is nothing to replace: return \(C\) unchanged.

```
clip_correlation_market(C: list, n_obs: int) -> list
```

### Constraints
- \(1 \le N \le 10\), \(2 \le T \le 500\); \(T < N\) and \(T = N\) are tested. \(C\) is exactly symmetric with ones
  on the diagonal and (up to the rounding of its entries to six decimals) positive semidefinite.
- No eigenvalue in the tests lies within \(10^{-6}\) of the edge. Repeated eigenvalues, among the signal or the
  noise, are tested.
- Every entry of \(R\) is checked to a relative tolerance of \(10^{-8}\) (absolute \(10^{-9}\)).

### What the interviewer is probing
- Can you connect the Marchenko–Pastur edge to a decision rule on a real matrix?
- Do you see why replacing noise eigenvalues by their **average** preserves the trace, and why the result
  depends only on the projector onto the signal eigenvectors?
- Do you know what cleaning does to a minimum-variance portfolio, and why the unit-diagonal rescale is needed?
