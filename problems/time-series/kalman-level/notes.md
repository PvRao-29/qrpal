### The idea
At any moment everything you know about the level is a mean and a variance. A new observation is a second,
independent, noisy estimate of the same number, and two such estimates are combined by weighting each with the
**other's** variance. Add the fact that the level drifts between observations (so the old belief gets wider) and
you have the whole filter: widen, then combine. This is the Kalman filter in its simplest form.

### Derivation
Suppose that after \(t-1\) observations \(x_{t-1} \sim N(m, P)\).

**Predict.** \(x_t = x_{t-1} + w_t\), so before seeing \(y_t\): \(x_t \sim N(m, S)\) with \(S = P + q\).

**Update.** \(y_t = x_t + v_t\) is an estimate of \(x_t\) with variance \(r\). For a normal prior and a normal
observation the posterior precision is the sum of the precisions and the mean is precision-weighted:

$$\frac{1}{P'} = \frac{1}{S} + \frac{1}{r}, \qquad m' = m + K\,(y_t - m), \qquad K = \frac{S}{S + r}, \qquad P' = (1 - K)\,S = K\,r .$$

For `[3, 0]` with \(q = r = p_0 = 1\): \(S = 2\), \(K = 2/3\), \(m = 2\), \(P = 2/3\); then \(S = 5/3\), \(K = 5/8\),
\(m = 2 - \tfrac58\cdot 2 = 0.75\), \(P = 5/8\).

**Steady state.** The variance recursion never looks at the data. Its fixed point satisfies \(S = P + q\) and
\(P = Sr/(S+r)\), i.e. \(S^2 - qS - qr = 0\). In terms of the gain and \(\lambda = q/r\):

$$K^2 + \lambda K - \lambda = 0 \quad\Longrightarrow\quad K = \frac{-\lambda + \sqrt{\lambda^2 + 4\lambda}}{2} = \frac{2}{1 + \sqrt{1 + 4/\lambda}} .$$

Once the gain is constant the update reads \(m \leftarrow m + K(y - m)\): an EMA with \(\alpha = K\).

**Likelihood.** Given the past, \(y_t\) is normal with mean \(m\) (the prediction) and variance \(F = S + r\). The
joint density is the product of these one-step densities:

$$\log L = -\tfrac12 \sum_t \Big[\ln(2\pi F_t) + \frac{(y_t - m_{t-1})^2}{F_t}\Big].$$

### Sanity checks
- \(q = 0\): \(K_t = 1/(t + r/p_0)\), a running average pooled with the prior, and the gain decays to 0.
- \(r \to 0\) or \(q \to \infty\): \(K \to 1\), trust the latest print. \(q \ll r\): \(K \approx \sqrt{q/r}\).
- \(q = r\) gives \(K = (\sqrt5 - 1)/2 \approx 0.618\); \(q = r/2\) gives exactly \(0.5\).
- Read backwards, \(\lambda = \alpha^2/(1-\alpha)\): choosing \(\alpha = 0.1\) asserts that the level's step variance
  is about 1% of the observation noise.
- In steady state the error variance is \(P = K r\): the filter is worth \(1/K\) fresh observations.

### Usual mistakes
- Skipping the predict step. Without \(S = P + q\) the gain falls like \(1/t\) and the filter stops listening.
- Guessing \(K = q/(q + r)\). The right comparison is the **predicted** variance \(S\) against \(r\), and \(S\)
  already contains the accumulated uncertainty.
- Using \(P\) or \(S\) instead of \(F = S + r\) in the likelihood, or updating before scoring the forecast error.
- Working with \(1/S\) when \(S\) can be zero (certain prior and \(q = 0\)).

### Follow-ups an interviewer asks next
- Why is an EMA "optimal"? (For a random walk seen in white noise, the EMA with \(\alpha = K\) minimises the
  tracking error among all linear filters of the past, and among all filters if the noise is normal.)
- What if the level mean-reverts instead? (State \(x_t = \phi x_{t-1} + w_t\): predict with \(m \leftarrow \phi m\),
  \(S = \phi^2 P + q\); the update is unchanged.)
- How do you fit \(q\) and \(r\)? (Maximise the log-likelihood above; only \(q/r\) affects the gain, the overall
  scale sets the variance of the forecast errors.)
- What do the forecast errors look like if the model is right? (Uncorrelated with variance \(F_t\). Autocorrelated
  errors mean the gain is wrong: positive means \(\alpha\) is too small.)
- Observations at irregular times? (Use \(q\,\Delta t\) in the predict step; the gain then adapts to each gap.)
