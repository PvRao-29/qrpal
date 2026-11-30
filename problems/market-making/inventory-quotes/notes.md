### The idea
Two separate questions. *What is the asset worth to me, given what I already hold?* That is the reservation
price, and inventory moves it. *How far from that value should I quote?* That is a trade-off between the
margin on a fill and how often fills come. The model answers each in one line and adds them.

### Derivation
**Reservation price.** Give the maker exponential utility \(-e^{-\gamma W}\) and let them hold \(q\) units to
the horizon, where the price is normal with mean \(s\) (the mid) and variance \(v = \sigma^2\tau\). Using
\(E[e^{aZ}] = e^{a\mu + a^2 v/2}\) for a normal \(Z\) with mean \(\mu\) and variance \(v\), cash \(x\) and
\(q\) units are worth the same as the sure amount

$$x + q\,s - \tfrac12\gamma\,q^2\,v.$$

The position is valued at the mid minus a risk charge that grows like \(q^2\), because its variance is
\(q^2 v\); a quadratic charge is what makes the skew linear in \(q\). Buying one more unit at \(p\)
leaves that unchanged when \(p = s - (2q + 1)\,\gamma v/2\); selling one at \(p\) does when
\(p = s - (2q - 1)\,\gamma v/2\). These two indifference prices average to

$$r = s - q\,\gamma\,\sigma^2\tau$$

and sit \(\gamma\sigma^2\tau\) apart. That gap is the first term of the spread: the risk charge for the one
unit a fill adds or removes.

**How far beyond indifference.** A fill a distance \(\delta\) beyond the indifference price is worth
\((1 - e^{-\gamma\delta})/\gamma\) in utility terms (just \(\delta\) when \(\gamma\) is small), and fills
arrive at a rate proportional to \(e^{-k\delta}\). Maximise the product:

$$k\,(1 - e^{-\gamma\delta}) = \gamma\,e^{-\gamma\delta} \quad\Longrightarrow\quad
\delta = \frac{1}{\gamma}\ln\!\Big(1 + \frac{\gamma}{k}\Big).$$

One such margin on each side gives the second term, \(\tfrac{2}{\gamma}\ln(1 + \gamma/k)\).

**The follow-up is the same step with \(\gamma \to 0\).** Then a fill is worth just \(\delta\), and for any
fill-rate curve \(\lambda(\delta)\)

$$\frac{d}{d\delta}\big[\delta\,\lambda(\delta)\big] = 0 \quad\Longleftrightarrow\quad
\delta = -\frac{\lambda(\delta)}{\lambda'(\delta)}:$$

quote where a 1% wider quote loses exactly 1% of the fills.

- Exponential, \(\lambda = Ae^{-k\delta}\): \(-\lambda/\lambda' = 1/k\), so \(\delta^* = 1/k\).
- Power law, \(\lambda = A(1 + \delta/\delta_0)^{-\beta}\): \(-\lambda/\lambda' = (\delta_0 + \delta)/\beta\), so
  \(\delta^* = \delta_0/(\beta - 1)\). For \(\beta \le 1\) fills thin out so slowly that wider is always
  better and there is no optimum.

**Numerics.** \(\ln(1 + x)/x \to 1\) as \(x \to 0\), so the spread tends to \(2/k\): two risk-neutral margins.
In floating point \(1 + x\) rounds away most of a tiny \(x\); use `log1p`, or the series
\(\tfrac2k - \tfrac{\gamma}{k^2} + \dots\)

### Sanity checks
- \(q = 0\): quotes are symmetric about the mid. Long: **both** quotes move down by \(q\gamma\sigma^2\tau\), so
  buyers find you first. The spread does not depend on \(q\).
- No time left: \(r\) is the mid and only the margin term remains.
- \(\gamma = 0.1,\ \sigma = 2,\ \tau = 0.5,\ k = 1.5\): risk term \(0.2\), margin term
  \(20\ln(16/15) = 1.291\), a little under the risk-neutral \(2/k = 1.333\).
- Faster-decaying fills (larger \(k\)) mean tighter quotes. \(A\) never appears: how busy the market is does
  not change where you quote, only how much you make.

### Does risk aversion always widen the spread?
Volatility and time always do. Risk aversion pulls both ways: it raises the risk term and *lowers* the margin
term, because a risk-averse maker prefers a smaller, surer margin. For small \(\gamma\) the spread is
\(\tfrac2k + \gamma\,(\sigma^2\tau - \tfrac1{k^2})\), so it widens only when \(\sigma^2\tau > 1/k^2\): when the
price risk over the horizon outweighs the width of the fill curve.

### What the model leaves out
- **Adverse selection.** Fills are assumed to say nothing about the next price move. If a fill costs you
  \(a\) on average afterwards, the margin is \(\delta - a\) and the best distance becomes \(a + 1/k\).
- **Queue priority and ticks.** Quotes here are continuous prices that fill at a smooth rate. Real quotes sit
  on a grid, behind other orders.
- **The horizon.** The skew fades as \(\tau \to 0\) because leftover inventory is simply marked at the mid. A
  desk that must be flat by the close needs a penalty on what is left, and then skews harder as time runs out;
  one that runs continuously uses a stationary version with a constant skew per unit.

### Usual mistakes
- Skewing up when long, or moving only one of the two quotes.
- \(\sigma\) for \(\sigma^2\), or dropping the time.
- `log(1 + gamma / k)` for tiny `gamma`, or dividing by zero at `gamma = 0`.
- \(\delta_0/\beta\) for the power law: the factor \(\delta\) in front changes the exponent that matters.

### Follow-ups an interviewer asks next
- **Why do both quotes move?** Inventory changes what the asset is worth to you, not how wide your margin
  should be. A long maker who only raised the ask would sell less, the opposite of what they want.
- **How would you estimate \(k\)?** Regress the log of the observed fill rate on distance from the mid; the
  slope is \(-k\).
- **How does this relate to `skewed_quote` in the ledger problem?** Its `skew` per unit of position is
  \(\gamma\sigma^2\tau\) here: risk aversion times the variance you carry.
