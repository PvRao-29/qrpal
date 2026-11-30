### The idea
Unbiasedness forces the weights to sum to one. What is left is a one-parameter family, and its variance is a
parabola in the weight.

### Derivation
$$V(w) = w^2 s_1^2 + (1 - w)^2 s_2^2 + 2w(1 - w)\,\rho s_1 s_2 .$$

Setting \(V'(w) = 0\) gives \(w\,(s_1^2 + s_2^2 - 2\rho s_1 s_2) = s_2^2 - \rho s_1 s_2\), so

$$w_1 = \frac{s_2^2 - \rho s_1 s_2}{s_1^2 + s_2^2 - 2\rho s_1 s_2}, \qquad
V_{\min} = \frac{s_1^2 s_2^2\,(1 - \rho^2)}{s_1^2 + s_2^2 - 2\rho s_1 s_2}.$$

The denominator is \(\mathrm{Var}(A - B)\). It is zero only when \(A - B\) is a constant (\(\rho = 1\) and
\(s_1 = s_2\)); then \(V\) is flat and no weight is special.

**Independent estimators.** Minimise \(\sum w_i^2 v_i\) subject to \(\sum w_i = 1\). The Lagrange condition
\(2 w_i v_i = \lambda\) gives \(w_i \propto 1/v_i\):

$$w_i = \frac{1/v_i}{\sum_j 1/v_j}, \qquad V_{\min} = \frac{1}{\sum_j 1/v_j}.$$

Precisions (inverse variances) add.

### Sanity checks
- Equal sds: \(w_1 = \tfrac12\) for every \(\rho\), and \(V = s^2(1 + \rho)/2\). At \(\rho = 0.5\) averaging only
  takes the variance from 1 to 0.75, and \(N\) equally correlated estimates never get below \(\rho s^2\).
- \(\rho = 0\), sds 1 and 2: weights 0.8 and 0.2, variance 0.8. The worse estimate still helps.
- **Weight outside \([0, 1]\).** This happens exactly when \(\rho\) exceeds (smaller sd)/(larger sd). The
  noisier estimate is then mostly the better one's error, amplified, so you *short* it to cancel shared noise.
  At \(\rho = 1\) with sds 1 and 2, \(2A - B\) has no noise at all.
- **Two sticks, two measurements.** Lengths \(a\) and \(b\), each reading has error variance \(\sigma^2\).
  Measuring each stick once gives variance \(\sigma^2\) each. Measure the sum \(S\) (end to end) and the
  difference \(D\) (side by side) instead: \(a = (S + D)/2\) has variance \((\sigma^2 + \sigma^2)/4 = \sigma^2/2\),
  and likewise \(b = (S - D)/2\). Both readings now inform both lengths.

### Usual mistakes
- Weights proportional to \(1/\text{sd}\) instead of \(1/\text{variance}\).
- Dropping the 2 on the cross term, or ignoring the correlation and using the independent formula.
- Clipping the weight to \([0, 1]\). The question did not ask for a long-only answer.

### Follow-ups an interviewer asks next
- *General covariance matrix \(\Sigma\)?* \(w = \Sigma^{-1}\mathbf 1/(\mathbf 1^\top\Sigma^{-1}\mathbf 1)\) with
  variance \(1/(\mathbf 1^\top\Sigma^{-1}\mathbf 1)\): the minimum-variance portfolio.
- *Minimum-variance hedge of \(A\) with \(B\)?* Minimising \(\mathrm{Var}(A - hB)\) gives \(h = \rho s_1/s_2\), the
  regression slope, and leaves \(s_1^2(1 - \rho^2)\).
- *The sds and \(\rho\) are themselves estimates. Now what?* The optimal weights are sensitive exactly where
  they are extreme (high \(\rho\)). Shrink toward equal weights or cap them.
