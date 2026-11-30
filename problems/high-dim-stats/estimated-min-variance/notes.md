### The idea
Whiten the problem. With \(Z = \Sigma^{-1/2}(n S)\Sigma^{-1/2} \sim W_N(n, I)\) and \(a = \Sigma^{-1/2}\mathbf 1\),
every ratio becomes a function of \(Z\) and the direction of \(a\). A standard Wishart matrix looks the same in
every orthonormal basis, so the direction does not matter: put \(a\) on the first axis. What remains depends on
\(N\) and the degrees of freedom \(n\) only, not on \(\Sigma\), \(\mu\) or any volatility.

### Derivation
**Out of sample.** \(\hat w \propto Z^{-1}a\) in whitened coordinates, so
\(\hat w^\top\Sigma\hat w/\sigma^2_{\min} = \lVert a\rVert^2\,\frac{a^\top Z^{-2}a}{(a^\top Z^{-1}a)^2} \overset{d}{=} \frac{(Z^{-2})_{11}}{((Z^{-1})_{11})^2}\).
Write the first column of \(Z^{-1}\) as \(((Z^{-1})_{11}, u)\). Then \((Z^{-2})_{11} = (Z^{-1})_{11}^2 + \lVert u\rVert^2\),
and the block inverse gives \(u/(Z^{-1})_{11} = -Z_{22}^{-1}z_{21}\). So the ratio is
\(1 + \lVert Z_{22}^{-1}z_{21}\rVert^2\). Given \(Z_{22}\), \(z_{21} \sim N(0, Z_{22})\), hence
\(E[\cdot \mid Z_{22}] = 1 + \operatorname{tr} Z_{22}^{-1}\), and \(Z_{22} \sim W_{N-1}(n, I)\):

$$\frac{E[\hat w^\top\Sigma\hat w]}{\sigma^2_{\min}} = 1 + \frac{N-1}{n - N} = \frac{n - 1}{n - N}, \qquad n > N .$$

**In sample.** \(\hat w^\top S\hat w = 1/(\mathbf 1^\top S^{-1}\mathbf 1) = \frac{1}{n}\cdot\frac{1}{a^\top Z^{-1}a}\),
and \(1/(Z^{-1})_{11}\) is the Schur complement of \(Z_{22}\), distributed \(\chi^2_{n - N + 1}\):

$$\frac{E[\hat w^\top S\hat w]}{\sigma^2_{\min}} = \frac{n - N + 1}{n}.$$

With the mean estimated, \(n = T - 1\): ratios \(\frac{T-2}{T-N-1}\) and \(\frac{T-N}{T-1}\). With the mean
known, \(n = T\).

### Sanity checks
- \(N = 1\): both ratios are 1 (the weight is 1; \(S\) is unbiased).
- \(N = 2\): the out-of-sample ratio is \(1 + t_n^2/n\) on average, \(1 + 1/(n-2)\). Ten days: \(8/7\).
- \(N/T \to y\): out of sample \(\to 1/(1-y)\), in sample \(\to 1 - y\). One year of daily data on 100 stocks
  (\(y \approx 0.4\)): about \(1.66\) and \(0.61\), so the realised risk is about \(2.7\times\) the reported one.
- The out-of-sample expectation blows up as \(T \downarrow N + 1\) even though \(S\) is still invertible there.

### Usual mistakes
- Using \(T\) instead of \(T - 1\) degrees of freedom when the mean is estimated (or the reverse).
- Thinking the answer depends on \(\Sigma\). It does not: the inefficiency is a pure dimension effect.
- Believing that dividing \(S\) by \(T\) instead of \(T-1\) changes the weights. It changes the in-sample
  variance only.
- Expecting the in-sample variance to be unbiased because \(S\) is. The optimiser picks the direction in which
  \(S\) happens to be smallest.

### Follow-ups an interviewer asks next
- *How many days per asset for at most 10% inflation?* \((N - 1)/(n - N) \le 0.1\), so \(n \ge 11N - 10\):
  about eleven observations per asset.
- *What about the tangency portfolio?* Worse: the mean is estimated too, with error of order \(1/\sqrt T\) that
  does not shrink with \(N\), and the bias grows with the number of assets.
- *How do shrinkage or clipping help?* They raise the smallest eigenvalues of \(S\), pulling \(\hat w\) towards
  equal weights; the out-of-sample variance falls, at the cost of a small bias.
- *Can you correct the in-sample number?* Multiply it by \(n/(n - N + 1)\) to make it unbiased for
  \(\sigma^2_{\min}\), but the portfolio you hold still has the out-of-sample variance.
