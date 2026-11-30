### The idea
Fisher information measures how sharply the probability of what you see changes when the parameter moves.
When you only see which bin an observation fell in, the "data" is a categorical variable with probabilities
\(p_j(\theta)\), and its information is \(\sum_j (\partial_\theta p_j)^2/p_j\). Each cut contributes through the
normal density at the cut: cuts where the density is high (near \(\mu\)) are informative, cuts far in the tails
are nearly worthless. The Cramér-Rao bound turns information into the best possible variance.

### Derivation
For a discrete observation with probabilities \(p_j(\theta)\), the score is \(\partial_\theta \log p_j\) and

$$I(\theta) = E\big[(\partial_\theta \log p_J)^2\big] = \sum_j p_j\Big(\frac{\partial_\theta p_j}{p_j}\Big)^2 = \sum_j \frac{(\partial_\theta p_j)^2}{p_j}.$$

With \(z_j = (c_j - \mu)/\sigma\), \(p_j = \Phi(z_j) - \Phi(z_{j-1})\), the chain rule gives
\(\partial_\mu p_j = -(\varphi(z_j) - \varphi(z_{j-1}))/\sigma\) and \(\partial_\sigma p_j = -(z_j\varphi(z_j) - z_{j-1}\varphi(z_{j-1}))/\sigma\).
The matrix entries are \(I_{ab} = \sum_j \partial_a p_j\,\partial_b p_j / p_j\).

**Bounds.** For \(n\) independent observations the information adds up to \(nI\). With \(\sigma\) known, any
unbiased estimator of \(\mu\) has variance at least \(1/(nI_{\mu\mu})\). With \(\sigma\) unknown, the bound is the
\((\mu, \mu)\) entry of \((nI)^{-1}\), \(I_{\sigma\sigma}/(n\det I)\), which is never smaller: not knowing a nuisance
parameter costs precision unless \(I_{\mu\sigma} = 0\) (symmetric cuts around \(\mu\)).

### Sanity checks
- One cut at \(\mu\): \(p = \tfrac12\), \(\partial_\mu p = \varphi(0)/\sigma\), so \(I = 4\varphi(0)^2/\sigma^2 = 2/(\pi\sigma^2)\):
  knowing only the sign keeps \(2/\pi \approx 64\%\) of the full information \(1/\sigma^2\). (The same \(2/\pi\) is the
  efficiency of the sample median, which also only uses signs around the centre.)
- Rounding to whole units (bins of width \(\sigma\)) keeps about 92% of the information; quartile bins about 81%.
- Information can only go up when you add a cut (you can always merge bins back); fine bins approach
  \(1/\sigma^2\).
- One cut cannot identify \(\mu\) and \(\sigma\) together: two bins have one free probability.

### Usual mistakes
- Forgetting the \(1/\sigma\) from the chain rule.
- Computing tail probabilities as \(1 - \Phi(z)\): for \(z > 8.3\) that is exactly 0 and the term becomes \(0/0\).
  Use `erfc` on the side the bin is on.
- Computing \(\varphi(z)^2\) before dividing by \(p\): at \(z = 29\) the square underflows while the ratio is fine.
- Inverting the bound the wrong way round: the unknown-\(\sigma\) bound is \([I^{-1}]_{\mu\mu}\), not \(1/I_{\mu\mu}\).

### Follow-ups an interviewer asks next
- *Where should a single cut go to learn the most about \(\mu\)?* At \(\mu\) itself: \(\varphi^2/(p(1-p))\) peaks at
  \(z = 0\). That is why a well-placed binary signal can still be useful.
- *Is the bound attained?* Asymptotically, by the MLE on the binned data (it is efficient), not by the naive
  "bin midpoint" average, which is biased.
- *What does this say about prices quoted in ticks?* A price rounded to a tick much smaller than its volatility
  loses almost nothing; when the tick is comparable to the move, a large share of the information is gone
  and naive variance estimates are biased.
- *What is observed information?* Minus the second derivative of the log-likelihood at the estimate, the
  sample version of \(I\); it is what Newton's method uses and what standard errors usually come from.
