### The idea
The direction of an order is evidence. Whoever lifts your offer is a little more likely to know the asset is
worth more, so its value *given that you were lifted* is above your prior. Quote the two conditional
expectations and you break even; quote the prior mean on both sides and the informed traders pick you off.

### Derivation
Let \(p = P(H)\) and \(\mu\) be the informed share. A buy has likelihood

$$P(B \mid H) = \mu + \tfrac{1-\mu}{2} = \tfrac{1+\mu}{2}, \qquad P(B \mid L) = \tfrac{1-\mu}{2}.$$

Bayes gives

$$P(H \mid B) = \frac{p(1+\mu)}{p(1+\mu) + (1-p)(1-\mu)}, \qquad
P(H \mid S) = \frac{p(1-\mu)}{p(1-\mu) + (1-p)(1+\mu)},$$

and the ask is \(V_L + (V_H - V_L)\,P(H \mid B)\), the bid the same with \(P(H \mid S)\).

In odds form a buy multiplies the odds of \(H\) by \(\lambda = \frac{1+\mu}{1-\mu}\) and a sell divides them by
it, so after \(b\) buys and \(s\) sells

$$\frac{P(H)}{P(L)} = \frac{p}{1-p}\;\lambda^{\,b-s}.$$

### Sanity checks
- \(p = \tfrac12\): \(P(H \mid B) = \tfrac{1+\mu}{2}\), so the spread is \(\mu\,(V_H - V_L)\), centred on the
  mean. With \(\mu = 0.3\) on 90/110 that is 97 at 103.
- \(\mu = 0\): no spread. \(\mu = 1\): quotes at the two values.
- In general the spread is \((V_H - V_L)\,\dfrac{4\mu\,p(1-p)}{1 - \mu^2(2p-1)^2}\), widest when you are least sure.
- \(P(B)\cdot\text{ask} + P(S)\cdot\text{bid} = E[V]\): your expected next quote is your current fair value.

### Usual mistakes
- Using \(\mu\) for \(P(B \mid H)\). Noise traders buy half the time too.
- Applying the even-prior shortcut (mean \(\pm\) half of \(\mu \times\) range) to a skewed prior. The quotes are
  not symmetric about the mean then.
- Thinking the order of the trades matters. Only \(b - s\) does.

### Follow-ups an interviewer asks next
- **Why does the first trade move you most?** A buy moves the belief by \(2\mu p(1-p)/(1 + \mu(2p-1))\),
  largest near \(p = \tfrac12\). As the belief nears 0 or 1, each trade, and the spread, matter less.
- **Do you make money?** Zero in expectation by construction: what you earn from noise traders is what you
  lose to informed ones. Real spreads add inventory and processing costs on top.
- **What if almost everyone is informed?** The spread approaches the whole range. Noise traders who care
  about price leave, and the market breaks down.
