### The idea
Portfolio variance is a double sum over pairs. With \(n\) strategies there are \(n\) variance terms but \(n(n-1)\)
covariance terms, so as \(n\) grows the covariances are all that is left. Diversification removes the
idiosyncratic part of the risk and nothing else.

### Derivation
For weights \(w\), volatilities \(\sigma\) and correlations \(\rho_{ij}\):

$$\operatorname{Var}\Big(\sum_i w_i R_i\Big) = \sum_i\sum_j w_i w_j \sigma_i \sigma_j \rho_{ij}.$$

Equal weights \(1/n\), common variance \(v\), common correlation \(\rho\): \(n\) diagonal terms \(v/n^2\) and
\(n(n-1)\) off-diagonal terms \(\rho v/n^2\), so

$$V(n) = \frac{v\,(1 + (n-1)\rho)}{n} = v\Big(\rho + \frac{1-\rho}{n}\Big) \ \xrightarrow{\,n\to\infty\,}\ \rho\,v.$$

The mean of the average is the common mean, so the Sharpe ratio is multiplied by
\(\sqrt{v/V(n)} = \sqrt{n/(1 + (n-1)\rho)}\), which is capped at \(1/\sqrt{\rho}\).
Being within a fraction \(t\) of the floor means \((1-\rho)/n \le t\rho\), so \(n = \lceil (1-\rho)/(t\rho) \rceil\).

Two assets with \(w\) on the first: \(\operatorname{Var} = w^2\sigma_1^2 + (1-w)^2\sigma_2^2 + 2w(1-w)\rho\sigma_1\sigma_2\).
Setting the derivative to zero,

$$w^* = \frac{\sigma_2^2 - \rho\sigma_1\sigma_2}{\sigma_1^2 + \sigma_2^2 - 2\rho\sigma_1\sigma_2}.$$

The denominator is \(\operatorname{Var}(R_1 - R_2)\), zero only for identical assets.

### Sanity checks
- \(\rho = 0\): \(V = v/n\) and the Sharpe grows like \(\sqrt{n}\). \(\rho = 1\): nothing changes.
- \(\rho = 0.25\): the Sharpe can at most double, however many strategies you add. At \(\rho = 0.5\) you are within
  3% of the variance floor with 34 strategies, and the first 5 already take you from \(v\) to \(0.6v\).
- With asset 1 the less volatile one, \(w^* = 1\) exactly when \(\rho = \sigma_1/\sigma_2\). Above that the
  minimum-variance portfolio shorts the more volatile asset. With \(\rho = 0\) the weights are inverse-variance:
  \(w^* = \sigma_2^2/(\sigma_1^2 + \sigma_2^2)\).
- The variance is positive only if \(\rho > -1/(n-1)\): many strategies cannot all be strongly negatively correlated.

### Usual mistakes
- Dropping the factor 2 on the cross term, or adding volatilities instead of variances.
- Saying "ten strategies cut risk by \(\sqrt{10}\)" without asking about their correlation.
- Using inverse-variance weights when the assets are correlated.

### Follow-ups an interviewer asks next
- Why is \(1/N\) hard to beat out of sample? (Optimised weights need \(N\) means and \(N(N+1)/2\) covariances;
  estimation error in them costs more than the optimisation gains unless the sample is very long.)
- How do you make a covariance estimate usable? (Shrink it towards a simple target, impose a factor structure, or
  clip the noisy small eigenvalues.)
- Minimum-variance weights for \(N\) assets? (\(w \propto \Sigma^{-1}\mathbf{1}\).)
- Would you add a strategy with a lower Sharpe? (Yes if its correlation with the book is low enough: the
  condition is \(\text{SR}_{\text{new}} > \rho \cdot \text{SR}_{\text{book}}\).)
