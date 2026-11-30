### The idea
A market is fair value plus and minus a multiple of your uncertainty, so you need a mean and a variance. Means
always add. Variances add when the terms are independent; when they are not, you add the covariances too.

### Derivation
**Dice.** One die has mean \((s+1)/2\) and variance \((s^2-1)/12\), so \(n\) dice have mean \(n(s+1)/2\) and
sd \(\sqrt{n(s^2-1)/12}\).

**Random count.** Given \(N\), the total has mean \(N\mu_X\) and variance \(N\sigma_X^2\). Averaging over \(N\),

$$E[S] = \mu_N\,\mu_X, \qquad \mathrm{Var}(S) = \underbrace{\mu_N\,\sigma_X^2}_{\text{noise in the terms}} +
\underbrace{\sigma_N^2\,\mu_X^2}_{\text{noise in the count}}.$$

**Cards.** Let the \(M\) unseen cards have mean \(m\) and population variance \(v\). One draw has variance
\(v\). Two different draws have covariance \(c\), and because the sum of all \(M\) cards is a constant,
\(0 = Mv + M(M-1)c\), so \(c = -v/(M-1)\). For \(n\) draws

$$\mathrm{Var} = n v + n(n-1)\,c = n v\,\frac{M-n}{M-1},$$

and the mean of the total is the known cards plus \(n m\).

### Sanity checks
- One d6 is \(3.5 \pm 1.71\); a hundred are \(350 \pm 17.1\). The width grows like \(\sqrt n\).
- \(\sigma_N = 0\) recovers a fixed count. A Poisson count gives \(\lambda E[X^2]\).
- Deal every unseen card (\(n = M\)) and the variance is 0. Deal one and it is \(v\).
- Three cards from a full deck (values 1 to 13): \(21 \pm 6.35\), against 6.48 without the correction.

### Usual mistakes
- Scaling the sd by \(n\). That is one die multiplied by \(n\), not \(n\) dice.
- Dropping \(\sigma_N^2\mu_X^2\). For dice-of-dice it is the larger of the two terms.
- Dividing by \(M - 1\) for \(v\), or using the full-deck mean after cards have been shown.
- Returning an sd where the variance was asked for.

### Follow-ups an interviewer asks next
- **Which \(z\)?** For a roughly normal total, 1.64 sd each side is a 90% interval and 0.67 a 50% one. Tighter
  quotes trade more and get picked off more.
- **The customer has seen a card you have not?** Their trades carry information: widen, and move toward the
  side they trade.
- **A market on the product of two dice?** Mean \(3.5^2 = 12.25\), variance
  \(E[X^2]^2 - E[X]^4 = (91/6)^2 - 3.5^4 \approx 79.97\).
