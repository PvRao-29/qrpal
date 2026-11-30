### The idea
Risk is measured by the standard deviation of returns, and it scales with the square root of time because
variances of independent returns add. The same variance also taxes growth: money compounds at the average
**log** return, and the log of a wobbling number is on average less than the log of its mean.

### Derivation
**Volatility.** With i.i.d. per-period returns of variance \(s^2\), a year of \(P\) periods has variance \(P s^2\),
so \(\sigma_{\text{ann}} = s\sqrt{P}\). The sample variance divides by \(n - 1\).

**Up, then down.** \((1 + x)(1 - x) - 1 = -x^2\). A round trip of \(\pm x\) always loses \(x^2\).

**Geometric mean.** \(g = \big(\prod_t (1 + r_t)\big)^{1/n} - 1 = \exp\big(\tfrac1n\sum_t \log(1 + r_t)\big) - 1\).

**The drag.** Expand \(\log(1 + r) \approx r - \tfrac12 r^2\) and average. With mean \(\mu\) and variance
\(\sigma^2\), \(E[r^2] = \sigma^2 + \mu^2\), so the mean log return is about \(\mu - \tfrac12\sigma^2 - \tfrac12\mu^2\).
Exponentiating adds \(\tfrac12\mu^2\) back:

$$g \approx \mu - \tfrac12\sigma^2.$$

**Leverage.** At leverage \(L\) the mean is \(L\mu\) and the variance \(L^2\sigma^2\):
\(g(L) \approx L\mu - \tfrac12 L^2\sigma^2\). Return grows linearly and the drag quadratically, so growth peaks at
\(L = \mu/\sigma^2\) and is back to zero at twice that.

### Sanity checks
- The test pairs (mean 1%, sd 5% per period): exact 0.876% against an estimate of 0.875% at 1x; 2.06% against
  2.00% at 4x, close to the peak; 0.32% against 0 at 8x; and \(-2.02\%\) against \(-2.5\%\) at 10x. A strategy that averages
  \(+10\%\) a period loses 2% a period. The estimate is excellent for small returns and still has the right sign
  and size at silly leverage.
- An index with 1% daily volatility pays a drag of \(0.01^2/2 \times 252 \approx 1.3\%\) a year. A fund that
  holds it at 3x pays nine times that, about 11% a year.
- Daily volatility of 1% is \(0.01\sqrt{252} \approx 16\%\) a year: the "rule of 16".

### Usual mistakes
- Dividing by \(n\), multiplying by \(P\) instead of \(\sqrt{P}\), or annualising the variance and forgetting
  the square root.
- Quoting the arithmetic mean as the growth rate, or thinking \(+x\) then \(-x\) is flat.
- Subtracting \(\sigma^2\) or \(\sigma/2\) instead of \(\sigma^2/2\), or mixing an annual mean with a daily sd.
- Applying the estimate to a short sample with the \(n - 1\) standard deviation: the expansion is in terms of
  the average squared deviation. For two returns the two differ by a factor of 2; for 250 it does not matter.

### Follow-ups an interviewer asks next
- Two strategies have the same average return and different volatility. Which compounds faster? (The calmer
  one, by half the difference in variance.)
- Does the drag show up in a Sharpe ratio? (No. Sharpe uses the arithmetic mean and is unchanged by leverage;
  the drag appears only when you compound.)
- What leverage maximises growth? (\(\mu/\sigma^2\), the Kelly fraction; beyond twice that the account shrinks.)
- Why does \(\sqrt{P}\) scaling fail in practice? (Autocorrelated returns: positive autocorrelation makes the
  annual volatility larger than \(s\sqrt{P}\), negative makes it smaller.)
