### The idea
A previous-tick return of stock \(a\) over \((t, t+k]\) is the latent move over \((\tau_{a1}, \tau_{a2}]\), between the last
prints before \(t\) and before \(t+k\). The two stocks' returns share only the latent steps inside both windows, and
each shared step contributes \(\rho\) to the covariance. So \(E[r_ar_b] = \rho\,E[\#\text{shared steps}]\), and linearity
turns that into a sum over steps of the probability that both windows cover the step, which factorises because the
print processes are independent.

### Derivation
- Step \(u \in (t, t+k]\), \(j = t + k - u\): covered by \(a\)'s window iff \(a\) prints somewhere in \([u, t+k]\):
  \(1 - q_a^{j+1}\) (\(q = 1 - p\)).
- Step \(u \le t\), \(m = t - u + 1\): covered iff no print in \([u, t]\) and a print in \((t, t+k]\): \(q_a^m(1 - q_a^k)\).
- $$E[\text{overlap}] = \sum_{j=0}^{k-1}(1 - q_a^{j+1})(1 - q_b^{j+1}) + (1 - q_a^k)(1 - q_b^k)\frac{q_aq_b}{1 - q_aq_b}.$$
- One stock with itself: \(\sum_j(1 - q^{j+1}) + (1 - q^k)\frac{q}{1-q} = k\). The variance is unbiased (stale prices
  move the window, not its expected length), so the ratio is \(\rho E[\text{overlap}]/k\).
- Large \(k\): \(E = k - D + o(1)\), \(D = q_a/p_a + q_b/p_b - 2q_aq_b/(1 - q_aq_b)\), so the measured correlation is about
  \(\rho(1 - D/k)\).

### Sanity checks
- \(p_a = p_b = 1\): no effect. \(p_a = p_b = 1/2\), \(k = 1\): both must print at the step (1/4), and then share
  \(1 + E[\min \text{ of the two lags}] = 1 + 1/3\) steps: \(E = 1/3\).
- \(p_a = 0.2\), \(p_b = 0.05\): \(D \approx 4 + 19 - 2(0.76/0.24) = 16.7\): it takes about 170 steps to see 90% of \(\rho\).

### Usual mistakes
- Assuming the returns of a stock that did not trade are "missing" rather than zero.
- Computing the expected sample correlation (a ratio of random sums) instead of the ratio of expectations.
- Forgetting the steps before \(t\): a stale price at \(t\) makes the window start early, and those steps can be shared.
- Simulating: fine to check, but the closed form is exact and fast.

### Follow-ups an interviewer asks next
- *How does Hayashi-Yoshida avoid this?* It multiplies each increment by every overlapping increment of the other
  stock, so every shared step is counted once: unbiased at any frequency (see "Covariance from Asynchronous
  Trades").
- *What else drives the Epps effect?* Lead-lag between stocks and microstructure noise; this model isolates the
  asynchrony part.
- *What about betas?* A beta estimated from fine-grid returns of an illiquid stock is biased toward zero for the same
  reason; Dimson-style regressions on lagged market returns are the classic fix.
