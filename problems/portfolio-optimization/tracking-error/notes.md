### The idea
Everything active is the ordinary portfolio algebra applied to \(x = w - b\): tracking error is the volatility
of \(x\), the information ratio its Sharpe ratio. The one new ingredient is the constraint \(\mathbf 1^\top x = 0\)
on an active bet, and its effect is clean: it strips the constant part out of the expected returns, because a
return every asset earns is already in the benchmark.

### Derivation
\(\text{TE} = \sqrt{x^\top\Sigma x}\) and \(\text{IR} = \mu^\top x/\text{TE}\).

Best bet: maximise \(\mu^\top x\) subject to \(\mathbf 1^\top x = 0\) and \(x^\top\Sigma x = \tau^2\). Stationarity
gives \(\mu - \lambda\mathbf 1 = 2\kappa\Sigma x\), so \(x \propto \Sigma^{-1}(\mu - \lambda\mathbf 1)\); the budget
gives \(\lambda = \mathbf 1^\top\Sigma^{-1}\mu / \mathbf 1^\top\Sigma^{-1}\mathbf 1 = b/a\), the mean of the global
minimum-variance portfolio. With \(\tilde\mu = \mu - (b/a)\mathbf 1\):

$$x^* = \tau\,\frac{\Sigma^{-1}\tilde\mu}{\sqrt{\tilde\mu^\top\Sigma^{-1}\tilde\mu}}, \qquad \text{IR}^* = \sqrt{\tilde\mu^\top\Sigma^{-1}\tilde\mu} = \sqrt{c - b^2/a}.$$

\(x^*\) is the direction \(h\) along which the efficient frontier moves: an active manager slides the benchmark
along the frontier direction, and the best IR is the slope of the frontier's asymptote.

Realised: \(d_t = r_t - r^b_t\), \(\text{TE} = s_d\sqrt P\), \(\text{IR} = (\bar d/s_d)\sqrt P\).

### Sanity checks
- Holding the benchmark: TE 0, IR undefined.
- One asset, overweight by \(x\): TE \(= |x|\sigma\), IR \(= \operatorname{sign}(x)\mu/\sigma\) (the 1.2 vs 1.0
  test: \(0.06/0.2 = 0.3\)).
- Adding the same number to every \(\mu_i\) changes neither the best bet nor its IR.
- TE is not \(|\sigma_w - \sigma_b|\): two portfolios with the same volatility can have a large TE.

### Usual mistakes
- Computing TE as the difference of the two volatilities.
- Forgetting the zero-sum constraint and getting \(x \propto \Sigma^{-1}\mu\), which loads on the market and
  is not an active bet in the benchmark's sense.
- Annualising the IR by \(P\) instead of \(\sqrt P\) (the mean scales by \(P\), the standard deviation by
  \(\sqrt P\)).
- Computing a realised TE with the divisor \(T\) when the statement says \(T - 1\), or skipping the mean (a
  "root mean square" of active returns mixes the IR into the TE).

### Follow-ups an interviewer asks next
- *Fundamental law?* \(\text{IR} \approx \text{IC}\sqrt{\text{breadth}}\): skill per bet times the square root of
  the number of independent bets.
- *What if the manager must also be long-only?* Then \(w = b + x \ge 0\) caps the underweights at the benchmark
  weights; small benchmark names cannot be underweighted much, which lowers the achievable IR (the transfer
  coefficient falls below one).
- *Ex-ante TE says 2%, realised is 4%. Why?* The risk model is wrong (estimated covariance, missing factors),
  the positions changed, or the period is too short to tell: a TE estimated from \(T\) periods has a relative
  standard error of about \(1/\sqrt{2T}\).
- *How do you split TE by asset?* Euler on \(x\): \(x_i(\Sigma x)_i/\text{TE}\) add up to the TE.
