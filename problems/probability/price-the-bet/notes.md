### The idea
A ticket with a fixed payout is worth payout \(\times\) P(win). All the work is in the binomial tail: exact by
summing the pmf, fast by the central limit theorem.

### Derivation
With \(X \sim \text{Binomial}(n, p)\),

$$\text{price} = \text{payout} \times \sum_{i=k}^{n} \binom{n}{i} p^i (1-p)^{n-i}.$$

Normal approximation: \(X\) has mean \(\mu = np\) and standard deviation \(\sigma = \sqrt{np(1-p)}\). \(X\) is
an integer, so \(\{X \ge k\}\) and \(\{X > k - 1\}\) are the same event; split the difference and cut at
\(k - \tfrac12\):

$$P(X \ge k) \approx 1 - \Phi\!\left(\frac{k - \tfrac12 - \mu}{\sigma}\right).$$

The 100-flip example has \(\mu = 50\), \(\sigma = 5\). Three levels of care:

| method | \(P(X \ge 60)\) | price of a 10 payout |
|---|---|---|
| "60 is \(2\sigma\) out, and 2.5% lies beyond \(2\sigma\)" | 0.025 | 0.25 |
| continuity correction, \(z = 9.5/5 = 1.9\) | 0.02872 | 0.2872 |
| exact binomial | 0.02844 | 0.2844 |

The back-of-envelope answer is about 12% too low; the corrected one is 1% too high. Either way the ticket is
not worth 1.

### Sanity checks
- \(k = 0\) gives the full payout, \(k > n\) gives 0, and the price falls as \(k\) rises.
- \(n\) odd, \(k = (n+1)/2\), \(p = \tfrac12\): exact and approximate prices are both payout / 2.
- \(P(X = 60) \approx 0.0108\) is more than a third of the answer, so "at least 60" and "more than 60" are
  very different bets. That single bar is what the half-step correction is about.

### Usual mistakes
- No continuity correction, or applying it the wrong way (\(k + \tfrac12\)).
- Dividing by the variance instead of the standard deviation.
- Reading "at least \(k\)" as "more than \(k\)".
- Quoting the expected profit (price minus cost) when asked for the price.
- Building the pmf by recurrence from \((1-p)^n\): for large \(n\) that starting value underflows to zero and
  every later term with it. Sum the terms directly or work in logs.

### Follow-ups an interviewer asks next
- When is the normal approximation poor? (Small \(np\) or \(n(1-p)\), where the binomial is skewed and a Poisson is better; and far tails, where the relative error grows.)
- Bound the tail with no table? (Chebyshev plus symmetry gives \(\le 1/8\); Hoeffding gives \(e^{-2 \cdot 10^2/100} \approx 0.135\). Both are loose.)
- The ticket pays 1 per head above 60 instead of a lump sum? (\(\sum_{i>60} (i - 60)P(X = i)\); under the normal approximation \(\sigma[\varphi(z) - z(1 - \Phi(z))]\).)
- Would you buy at the fair price? (A risk-neutral buyer is indifferent; with zero edge Kelly says stake nothing.)
