### The idea
Long-run wealth is \(W_T = W_0\exp(\text{growth}\cdot T + \text{noise of order }\sqrt T)\), so maximising
long-run wealth almost surely means maximising the drift of \(\log W\). Itô's lemma turns that drift into a
mean–variance objective with risk aversion exactly 1, which is why the Kelly portfolio is the tangency
direction scaled by a definite amount, and why everything about fractional Kelly is a function of the maximum
Sharpe ratio alone.

### Derivation
\(dW/W = (r_f + w^\top e)\,dt + w^\top dB\) with \(e = \mu - r_f\mathbf 1\). Itô:
\(d\log W = (r_f + w^\top e - \tfrac12 w^\top\Sigma w)\,dt + w^\top dB\). Hence

$$g(w) = r_f + w^\top e - \tfrac12 w^\top\Sigma w, \qquad w^* = \Sigma^{-1}e, \qquad g^* = r_f + \tfrac12 H,\quad H = e^\top\Sigma^{-1}e .$$

At \(fw^*\): \(g = r_f + (f - \tfrac{f^2}{2})H\), and the volatility of log wealth is \(f\sqrt H\).

**Drawdown.** \(X_t = \log W_t - \log W_0\) is a Brownian motion with drift \(m = r_f + (f - f^2/2)H\) and
variance rate \(s^2 = f^2H\). For \(m > 0\), \(\exp(-2mX_t/s^2)\) is a martingale; stopping it at the first hit of
\(-a\) (or \(+\infty\)) gives \(P(\text{hit } {-a}) = e^{-2ma/s^2}\). With \(a = -\log L\):

$$P(\text{wealth ever reaches } L\,W_0) = L^{2m/s^2} \;\overset{r_f = 0}{=}\; L^{2/f - 1}.$$

With \(r_f = 0\), \(2m/s^2 = (2f - f^2)H/(f^2H)\): the \(H\) cancels, so the answer is universal.

### Sanity checks
- One asset: \(w^* = (\mu - r_f)/\sigma^2\), the continuous Kelly fraction.
- \(f = 2\): growth back to \(r_f\) with four times the variance of \(f = 1\); beyond 2, you lose to cash.
- Full Kelly halves your wealth at some point with probability \(1/2\), and loses 90% with probability \(1/10\).
  Half Kelly: \(1/8\) and \(1/1000\), for three quarters of the excess growth.
- \(P(L_1L_2) = P(L_1)P(L_2)\): falling by \(L_1L_2\) requires falling by \(L_1\) first.

### Usual mistakes
- Maximising the arithmetic mean \(w^\top e\) (no \(-\tfrac12 w^\top\Sigma w\)), which says "lever forever".
- Using \(\mu\) instead of excess returns, or forgetting that cash earns \(r_f\) in the growth rate.
- Treating the Gaussian formula as exact for discrete bets with fat tails: \(E\log(1 + w^\top R)\) penalises
  large losses more than its quadratic approximation does, so the true Kelly fraction is smaller.
- Getting the drawdown sign wrong: with \(m \le 0\) the walk hits every level for sure.

### Follow-ups an interviewer asks next
- *Why do practitioners bet half Kelly?* The growth curve is flat at the top and steep beyond it: estimation error
  in \(\mu\) makes the true Kelly fraction uncertain, and overestimating it is far more costly than
  underestimating it. Half Kelly also cuts drawdown probabilities from \(L\) to \(L^3\).
- *Kelly and mean–variance?* Kelly is the mean–variance portfolio with risk aversion 1; fractional Kelly with
  \(f = 1/\gamma\) is the mean–variance investor with risk aversion \(\gamma\).
- *Expected time to double?* For \(m > 0\), the hitting time of \(\log 2\) has mean \(\log 2/m\) (Wald).
- *Leverage constraints?* Maximise \(g\) subject to \(\sum|w_i| \le \ell\): a QP whose solution is the Kelly
  portfolio of a subset, like the long-only problem.
