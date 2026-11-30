### The idea
Multiplying a geometric sum by \(r\) shifts it one place along. Subtract the shifted copy from the original and
everything cancels except the two ends. Every formula below is that trick, or its derivative.

### Derivation
**Finite sum.** Let \(S = a + ar + \dots + ar^{n-1}\). Then \(rS = ar + \dots + ar^{n}\), and

$$S - rS = a - ar^n \quad\Longrightarrow\quad S = a\,\frac{1 - r^n}{1 - r} \quad (r \ne 1), \qquad S = na \quad (r = 1).$$

**Infinite sum.** If \(|r| < 1\) then \(r^n \to 0\) and \(S \to \dfrac{a}{1-r}\). If \(|r| \ge 1\) the terms do
not shrink to zero, so the sum cannot converge. (For \(r = -1\) the partial sums bounce between \(a\) and 0.)

**Weighted sum.** Differentiate \(\sum_{k \ge 0} r^k = \dfrac{1}{1-r}\) term by term:

$$\sum_{k\ge1} k\,r^{k-1} = \frac{1}{(1-r)^2} \quad\Longrightarrow\quad \sum_{k\ge1} k\,r^{k} = \frac{r}{(1-r)^2}.$$

Without calculus: \(\sum_k k r^k\) is a stack of geometric tails, \(\sum_{j\ge1}\sum_{k\ge j} r^k = \sum_{j\ge1}
\dfrac{r^j}{1-r}\), which is the same thing.

**Annuity.** The payments form a geometric series with first term \(\dfrac{P}{1+i}\) and ratio \(\dfrac{1}{1+i}\):

$$\text{PV} = \frac{P}{1+i}\cdot\frac{1 - (1+i)^{-n}}{1 - \frac{1}{1+i}} = P\,\frac{1 - (1+i)^{-n}}{i}, \qquad
\text{perpetuity} = \frac{P}{i} \;\; (n \to \infty,\ i > 0).$$

### Sanity checks
- \(1 + 2 + \dots + 2^{9} = 2^{10} - 1 = 1023\): one less than the next power.
- \(\sum_{k\ge1} k/2^k = 2\). With \(r = 5/6\) the weighted sum is 30, and \(\tfrac16 \cdot \tfrac65 \cdot 30 = 6\)
  is the expected number of rolls until the first six.
- A perpetuity of 5 at 4% is worth 125, because 125 earns exactly 5 a year. An annuity is the difference of two
  perpetuities, one starting now and one starting in \(n\) periods.
- As \(i \to 0\) the annuity tends to \(nP\): no discounting.

### Usual mistakes
- Off by one in the exponent: \(n\) terms end at \(r^{n-1}\), and the numerator has \(r^n\).
- Dividing by \(1 - r\) when \(r = 1\).
- Returning \(a/(1-r)\) for \(|r| \ge 1\). The formula still produces a number; the series does not.
- Answering \(\dfrac{1}{(1-r)^2}\) for the weighted sum: that is \(\sum k\,r^{k-1}\), one power of \(r\) short.
- Treating the first annuity payment as happening today (that is an annuity-due, worth \(1 + i\) times more).

### Follow-ups an interviewer asks next
- \(\sum_{k\ge1} k^2 r^k\)? (Differentiate again: \(\dfrac{r(1+r)}{(1-r)^3}\).)
- A perpetuity whose payment grows at rate \(g < i\)? (\(\dfrac{P}{i - g}\): the ratio becomes \(\dfrac{1+g}{1+i}\).)
- Expected number of flips until the first head, for a coin with \(P(H) = p\)? (\(\sum_k k\,p(1-p)^{k-1} = 1/p\).)
- Price of a bond with coupon \(c\), face value 1, \(n\) periods, yield \(i\)? (\(c\,\dfrac{1-(1+i)^{-n}}{i} + (1+i)^{-n}\).)
