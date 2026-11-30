### The idea
OLS standard errors assume the errors are i.i.d. Here the "error" is the random walk \(y\) itself, whose
covariance \(\sigma^2\min(s, t)\) is anything but. Everything follows from two facts about a linear estimator
\(\hat b = c'y\): \(\mathrm{Var}(\hat b) = c'\,\mathrm{Cov}(y)\,c\), and \(E[y'Ny] = \mathrm{tr}(N\,\mathrm{Cov}(y))\) for the
quadratic form \(\mathrm{RSS} = y'(I - H)y\).

### Derivation
With \(\tilde x = x - \bar x\), \(\hat b = \tilde x'y/S_{xx}\). Write \(\min(s,t) = \#\{k \le s, k \le t\}\); then
$$\tilde x'\Sigma\tilde x = \sum_{k=1}^n\Big(\sum_{t \ge k}\tilde x_t\Big)^2 =: Q, \qquad \mathrm{Var}(\hat b) = \frac{\sigma^2 Q}{S_{xx}^2}.$$
(Equivalently \(\hat b = \sum_k e_k\,T_k/S_{xx}\) with tail sums \(T_k = \sum_{t\ge k}\tilde x_t\): shock \(k\) moves every
later \(y\).) For the reported variance, \(H = P_{\mathbf 1} + P_{\tilde x}\), and
$$\frac{E[\mathrm{RSS}]}{\sigma^2} = \underbrace{\tfrac{n(n+1)}{2}}_{\mathrm{tr}\,\Sigma} - \underbrace{\tfrac{(n+1)(2n+1)}{6}}_{\mathbf 1'\Sigma\mathbf 1/n} - \frac{Q}{S_{xx}} = \frac{n^2-1}{6} - \frac{Q}{S_{xx}}, \qquad
\text{ratio} = \frac{(n-2)\,Q}{S_{xx}(n^2-1)/6 - Q}.$$
For \(x = 0, 1, 2\): \(Q = 0 + 1 + 1 = 2\), \(S_{xx} = 2\), ratio \(= 1\cdot2/(2\cdot\frac86 - 2) = 3\).

**Both random walks.** With \(M\) the centring matrix and \(A = M\Sigma\): \(E[S_{xx}] = \sigma_x^2\,\mathrm{tr}A\),
\(E[S_{xx}^2] = \sigma_x^4\big(2\,\mathrm{tr}A^2 + (\mathrm{tr}A)^2\big)\) (Gaussian quadratic forms), and
\(E[S_{xy}^2] = E[x'M\,yy'\,Mx] = \sigma_y^2 E[x'M\Sigma Mx] = \sigma_x^2\sigma_y^2\,\mathrm{tr}A^2\), with
$$\mathrm{tr}A = \frac{n^2-1}{6}, \qquad \mathrm{tr}A^2 = \frac{(n^2-1)(2n^2+7)}{180}.$$
So \(E[S_{xy}^2]/E[S_{xx}]^2 \to (2/180)/(1/36) = 2/5\): \(\hat b\) has a spread of order \(\sigma_y/\sigma_x\) that **does
not shrink** with \(n\), while the reported standard error shrinks like \(1/\sqrt n\). Hence \(t \sim \sqrt n\) and
\(R^2\) stays bounded away from 0 (Phillips 1986).

### Sanity checks
- The ratio is invariant to rescaling or shifting \(x\), and to \(\sigma\).
- An i.i.d. regressor gives a ratio of order 1 (for \(n = 1000\) the median is about 0.7): white noise has no
  low-frequency component that can line up with the walk, and the huge residual variance is reported honestly.
  The damage needs a **persistent** regressor: for a trend or a random walk the ratio grows linearly in \(n\).
- \(n = 2\): one step each, \(S_{xy} = e_2f_2/2\), \(E[S_{xy}^2] = 1/4\).

### Usual mistakes
- Thinking more data fixes it. The ratio grows with \(n\); the bias of the inference gets worse, not better.
- \(E[\mathrm{RSS}] = (n - 2)\sigma^2\): true only for i.i.d. errors.
- Building the \(n \times n\) matrix: \(O(n^2)\) memory and time when tail sums give \(O(n)\).
- Forgetting that the centring \(1/n\) terms make the follow-up's moments look rational; they are still polynomials.

### Follow-ups an interviewer asks next
- *How do you tell a spurious regression from a real relation between prices?* Test the residuals for a unit root
  (Engle–Granger) or regress differences on differences; a real cointegrating relation leaves stationary residuals.
- *What does Durbin–Watson show here?* Close to 0: residuals are a random walk. Granger and Newbold's rule of thumb:
  \(R^2 > \) DW is a warning sign.
- *Does HAC fix the t-statistic?* No: with a unit root there is no finite long-run variance to estimate. Differencing does.
