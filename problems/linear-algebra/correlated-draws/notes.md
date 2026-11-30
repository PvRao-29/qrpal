### The idea
For any matrix \(M\) and any random vector \(z\), \(\operatorname{Cov}(Mz) = M\operatorname{Cov}(z)M^\top\). Feed
in independent unit-variance draws and the output has covariance \(MM^\top\). So manufacturing a covariance
\(\Sigma\) means finding some \(M\) with \(MM^\top = \Sigma\), and the Cholesky factor is the cheapest one.
Running the map backwards turns correlated data into independent coordinates, where "distance" means "number of
standard deviations".

### Derivation
**Correlate.** With \(E[z] = 0\) and \(E[zz^\top] = I\):

$$\operatorname{Cov}(Lz) = E[Lzz^\top L^\top] = L\,I\,L^\top = \Sigma .$$

For two assets, \(L = \begin{pmatrix} \sigma_1 & 0 \\ \rho\sigma_2 & \sigma_2\sqrt{1-\rho^2} \end{pmatrix}\), so
\(x_1 = \sigma_1 z_1\) and \(x_2 = \sigma_2\big(\rho z_1 + \sqrt{1-\rho^2}\,z_2\big)\).

**Whiten.** \(Lz = x\) is triangular. Solve it from the top (forward substitution):

$$z_i = \frac{1}{L_{ii}}\Big(x_i - \sum_{k<i} L_{ik}\,z_k\Big) .$$

**Mahalanobis.** With \(d = x - \mu\) and \(\Sigma^{-1} = L^{-\top}L^{-1}\),

$$d^\top \Sigma^{-1} d = (L^{-1}d)^\top (L^{-1}d) = \lVert L^{-1}d \rVert^2 ,$$

the ordinary squared length of the whitened deviation. No inverse is ever formed.

### Sanity checks
- Unit variances, correlation \(\rho\): the squared distance of \((1, 1)\) is \(2/(1+\rho)\) and of \((1, -1)\)
  is \(2/(1-\rho)\). At \(\rho = 0.9\) the second is a 4.5 standard deviation event although each asset moved
  by one. That is how a spread blow-out hides inside two ordinary-looking moves.
- Uncorrelated assets: the squared distance is the sum of the squared z-scores.
- If \(x \sim N(\mu, \Sigma)\), the squared distance is chi-square with \(n\) degrees of freedom, with mean
  \(n\). A typical distance is about \(\sqrt{n}\), not 1.
- In the eigenbasis of \(\Sigma\), \(d^\top\Sigma^{-1}d = \sum_i (q_i \cdot d)^2/\lambda_i\): deviations along
  low-variance directions count the most.

### Usual mistakes
- Scaling each draw by its volatility only. The variances come out right and every correlation is zero.
- Multiplying by \(L^\top\) instead of \(L\): the covariance becomes \(L^\top L\), a different matrix.
- Forming \(\Sigma^{-1}\). A triangular solve is \(O(n^2)\) and more accurate.
- Reporting the squared distance, or judging a distance of 3 in 50 dimensions as an outlier.

### Follow-ups an interviewer asks next
- Is \(L\) the only matrix that works? (No. \(LU\) works for any orthogonal \(U\), for instance the symmetric
  square root \(Q\Lambda^{1/2}Q^\top\). The Mahalanobis distance is the same for all of them.)
- \(\Sigma\) is singular, say from fewer observations than assets. Now what? (Cholesky breaks down. Use
  \(x = Q\Lambda^{1/2}z\) with only the non-zero eigenvalues.)
- Which threshold flags a 1% outlier for two assets? (Squared distance above 9.21, the chi-square quantile:
  \(e^{-9.21/2} = 0.01\).)
- Does reordering the assets change anything? (It changes \(L\), but not the distribution of the simulated
  vector, nor any distance.)
