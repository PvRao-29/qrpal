### The idea
In terms of the scores \(z_i = x_i^\top b\), each observation contributes \(\log(1 + e^{z_i}) - y_i z_i\) to the
loss. That function is smooth and convex, its derivative is \(\sigma(z) - y\), and
\(\sigma' = \sigma(1 - \sigma)\). Everything follows from those two facts.

### Derivation
Since \(\log p = z - \log(1 + e^z)\) and \(\log(1 - p) = -\log(1 + e^z)\),

$$L(b) = \frac1n \sum_i \big[\log(1 + e^{z_i}) - y_i z_i\big], \qquad
\nabla L = \frac1n X^\top (p - y), \qquad
\nabla^2 L = \frac1n X^\top W X, \quad W = \operatorname{diag}\big(p_i (1 - p_i)\big).$$

- **Convex**: \(v^\top \nabla^2 L\, v = \tfrac1n \sum_i w_i (x_i^\top v)^2 \ge 0\), strictly positive when \(X\) has full
  column rank.
- **No closed form**: \(\nabla L = 0\) reads \(X^\top p(b) = X^\top y\), and \(p\) is a sigmoid of \(b\).
- **Newton = IRLS**: \(b^{+} = b - (X^\top W X)^{-1} X^\top (p - y) = (X^\top W X)^{-1} X^\top W \tilde z\) with
  working response \(\tilde z = Xb + W^{-1}(y - p)\). Each step is a weighted least-squares fit with weights that
  depend on the current \(b\). The \(1/n\) cancels.
- **Stable evaluation**: \(\log(1 + e^{z}) = \max(z, 0) + \log(1 + e^{-|z|})\).

### Sanity checks
- At \(b = 0\) the loss is \(\log 2 \approx 0.693\) for any data: the score to beat.
- First step from zero: \(W = I/4\), so \(b_1 = 4\,(X^\top X)^{-1} X^\top (y - \tfrac12)\), four times an OLS fit.
- Intercept only: \(X^\top p = X^\top y\) forces \(p = \bar y\), so \(b = \log\frac{\bar y}{1 - \bar y}\); with
  \(\bar y = 3/4\) that is \(\log 3\).
- Intercept plus a 0/1 dummy: the dummy's coefficient is the log odds ratio between the two groups.
- Convergence is quadratic: correct digits roughly double per step, so five or six steps is typical.

### Usual mistakes
- Overflow in \(e^{z}\), or \(\log 0\) once \(p\) rounds to 0 or 1.
- The sign: the gradient of the *negative* log-likelihood is \(X^\top (p - y)\), not \(X^\top (y - p)\).
- Dropping the weights and using \(X^\top X\). That is only right at \(b = 0\).
- Using the \(\pm 1\) loss \(\log(1 + e^{-yz})\) with 0/1 labels.

### Follow-ups an interviewer asks next
- What happens under perfect separation? (No maximiser exists: scaling \(b\) along a separating direction keeps
  raising the likelihood, so coefficients diverge, the weights go to zero and the Hessian becomes singular. A
  penalty or a prior fixes it.)
- Logit versus probit? (Only the link differs, \(\sigma\) against the normal CDF \(\Phi\). Fits are nearly
  identical; logit coefficients are about 1.6 to 1.8 times larger.)
- How do you test a coefficient? (Standard errors come from \((X^\top W X)^{-1}\) at the optimum, with \(W\) not
  divided by \(n\). The Wald statistic \((\hat b_j / \mathrm{se}_j)^2\) is asymptotically \(\chi^2_1\).)
- Why not regress the 0/1 outcome by least squares? (Fitted probabilities leave \([0, 1]\) and the errors are
  heteroskedastic.)
