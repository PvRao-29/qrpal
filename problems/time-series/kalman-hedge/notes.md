### The idea
Exactly the loop of "Tracking a Hidden Level": widen the belief because \(\beta\) drifted, then combine it with
the new observation. The only change is that \(y_t\) sees \(\beta_t\) through \(x_t\). Read \(y_t/x_t\) as a noisy
reading of \(\beta_t\): its noise variance is \(r/x_t^2\), so a pair is worth \(x_t^2/r\) units of precision. A large
\(|x_t|\) is informative, \(x_t = 0\) says nothing. The prediction errors this leaves behind are your test of the
model.

### Derivation
After \(t-1\) steps \(\beta_{t-1} \sim N(b, P)\).

**Predict.** \(\beta_t \sim N(b, S)\) with \(S = P + q\). Then \(\hat y_t = b\,x_t\), with
\(F_t = \mathrm{Var}(y_t \mid \text{past}) = x_t^2 S + r\) and \(\mathrm{Cov}(\beta_t, y_t \mid \text{past}) = S x_t\).

**Update.** Condition the jointly normal pair \((\beta_t, y_t)\) on \(y_t\):

$$K_t = \frac{S\,x_t}{x_t^2 S + r}, \qquad b \leftarrow b + K_t\,(y_t - b\,x_t), \qquad P \leftarrow S - K_t x_t S = \frac{S\,r}{F_t},$$

that is, \(1/P = 1/S + x_t^2/r\). For `[2, 3]`, `[1, 2]`, \(q = 0\), \(r = p_0 = 1\): \(F = 2\), \(K = \tfrac12\),
\(b = 1\), \(P = \tfrac12\); then \(F = 3\), \(K = \tfrac13\), \(b = 1 + \tfrac13(3 - 2) = \tfrac43\), \(P = \tfrac16\).

**Innovations.** \(e_t = (y_t - b_{t-1}x_t)/\sqrt{F_t}\), computed **before** the update. Each is a normal
surprise divided by its own standard deviation, so under the model they are i.i.d. \(N(0, 1)\), and
\(\log L = -\tfrac12\sum_t[\ln(2\pi F_t) + e_t^2]\).

### Sanity checks
- \(x_t = 1\) gives the level filter; \(x_t = 0\) gives \(K = 0\), \(P = S\), \(e_t = y_t/\sqrt r\).
- \(q = 0\) is recursive least squares: \(P_t^{-1} = p_0^{-1} + \sum x_s^2/r\) and
  \(b_t = P_t\,(\beta_0/p_0 + \sum x_s y_s/r)\), a Bayesian regression through the origin.
- **Tuning from innovations** (simulated: \(q = 10^{-4}\), \(r = 0.25\), \(x \approx 50\)). Right model: variance 0.995,
  lag-1 autocorrelation 0.00. \(q\) 100 times too small: the estimate lags, errors persist, variance 6.3 and
  autocorrelation \(+0.74\). \(q\) 100 times too large: it chases noise, autocorrelation \(-0.31\). Both \(q\) and \(r\)
  4 times too large: the betas are unchanged and only the variance moves, to 0.25. So the **autocorrelation sets
  \(q/r\)** and the **variance sets the overall scale**; maximising \(\log L\) does both at once.

### Usual mistakes
- Running the level filter on \(y_t/x_t\) with noise \(r\): every pair counts the same, which is wrong unless
  \(|x_t| = 1\), and it divides by zero at \(x_t = 0\).
- Building the innovation from the **updated** \(b\): it has already seen \(y_t\), so the errors look small and
  white whatever \(q\) is.
- Standardising by \(\sqrt r\) or \(\sqrt S\) instead of \(\sqrt{x_t^2 S + r}\).
- Skipping the predict step, which turns the filter into a static regression that stops adapting.

### Follow-ups an interviewer asks next
- Add an intercept? (State \((\alpha_t, \beta_t)\), observation row \(h_t = (1, x_t)\): \(F = h_t S h_t^\top + r\),
  \(K = S h_t^\top/F\), \(P = S - K h_t S\). The same algebra with a 2 by 2 matrix.)
- How do you trade it? (The innovation \(y_t - b_{t-1}x_t\) is the spread against a hedge ratio fixed before
  \(y_t\) arrived, and \(e_t\) is its z-score: enter when \(|e_t|\) is large, sized by \(b_{t-1}\).)
- How does it compare with a rolling regression? (No window to choose and nothing drops out abruptly; with
  \(x\) roughly constant it is an EMA of \(y/x\) whose gain is set by \(q x^2/r\).)
- What does \(p_0\) do? (A large \(p_0\) is a vague prior: the first pair sets \(b_1 \approx y_1/x_1\).)
