### The idea
Transfer entropy is a conditional mutual information: \(I(\text{next } y;\ \text{past } x \mid \text{past } y)\). Conditioning on the
target's own past removes what \(y\) could have predicted about itself; what is left is information that only the
source's past supplies. With the plug-in distribution, the identity \(I(A;C\mid B) = H(A,B) + H(B,C) - H(B) - H(A,B,C)\)
reduces it to four entropies of the same samples.

### Derivation
**Plug-in TE.** Slide a window over the series. For each \(t\) from \(\max(k,l) - 1\) to \(n - 2\), record
\((y_{t+1}, y_t^{(k)}, x_t^{(l)})\) and count. With \(N\) samples,
$$\widehat{\mathrm{TE}} = \hat H(Y_+, Y^{(k)}) + \hat H(Y^{(k)}, X^{(l)}) - \hat H(Y^{(k)}) - \hat H(Y_+, Y^{(k)}, X^{(l)}),$$
which equals the double sum in the statement exactly because every marginal comes from the same samples.

**Gaussian VAR(1).** \(Y_{t+1} = a_{yx}X_t + a_{yy}Y_t + \varepsilon^y_{t+1}\) with \(\varepsilon^y_{t+1}\) independent of \((X_t, Y_t)\). So
\(\operatorname{Var}(Y_{t+1}\mid X_t, Y_t) = Q_{yy}\) and \(\operatorname{Var}(Y_{t+1}\mid Y_t) = a_{yx}^2\operatorname{Var}(X_t\mid Y_t) + Q_{yy}\). For Gaussians
\(I = \tfrac12\log_2\) of the ratio of conditional variances:
$$\mathrm{TE}_{X\to Y} = \tfrac12\log_2\Big(1 + \frac{a_{yx}^2\,\operatorname{Var}(X_t\mid Y_t)}{Q_{yy}}\Big), \qquad \operatorname{Var}(X_t\mid Y_t) = \frac{\det S}{S_{yy}},$$
where \(S\) is the stationary covariance, the solution of \(S = ASA^\top + Q\) (three linear equations for
\(S_{xx}, S_{xy}, S_{yy}\)). Use `log1p`: for weak coupling the ratio is \(1 + 10^{-6}\). The contemporaneous noise
correlation \(Q_{xy}\) enters only through \(S\); with \(a_{yx} = 0\) the TE is exactly 0, however correlated the noise.

This is Granger causality: \(2N\ln 2 \cdot \widehat{\mathrm{TE}}\) is the log-likelihood-ratio statistic for adding lagged \(x\) to an
autoregression of \(y\), asymptotically \(\chi^2\) with as many degrees of freedom as added coefficients.

### Sanity checks
- \(x = y\): the source's past is the target's past, TE = 0.
- \(y_{t+1} = x_t\) exactly: TE equals the conditional entropy of \(y_{t+1}\) given \(y_t^{(k)}\): everything not predictable
  from \(y\)'s own past comes from \(x\).
- Independent series: the true TE is 0 but the plug-in estimate is positive, of the order of
  (number of free cells) / \((2N\ln 2)\) bits, and it grows quickly with \(k\) and \(l\).
- The pinned Gaussian case: \(\mathrm{TE} = 0.406\) bits from \(x\) to \(y\) and exactly 0 back.

### Usual mistakes
- Using all \(n\) observations for the marginals and \(n - 1\) for the joint: the identity then fails, and the result
  can be negative.
- Off-by-one alignment: predicting \(y_t\) from \(x_t\) measures contemporaneous dependence, not lead.
- Forgetting to condition on \(y\)'s past: a lagged MI between \(x_t\) and \(y_{t+1}\) is positive whenever both are
  autocorrelated and contemporaneously correlated, with no lead at all.
- Comparing TEs computed with different \(k\), \(l\) or bin counts: their biases differ.

### Follow-ups an interviewer asks next
- *Is a positive TE evidence of a lead?* Compare with a null: shift \(x\) by a random block offset or shuffle it in
  blocks (keeping its autocorrelation), recompute, and look at where the observed value falls; correct the bias as
  in the plug-in problem.
- *A common driver?* Two series driven by a third with different delays show TE without any direct link;
  condition on the driver (conditional TE) if you observe it.
- *Discretisation?* Signs throw away magnitudes; equal-frequency bins keep the cells populated; for continuous
  data with near-Gaussian dynamics a linear Granger test is the efficient version of the same question.
