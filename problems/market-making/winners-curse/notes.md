### The idea
Your bid is accepted only when the owner, who knows \(V\), is happy to sell at that price. So the value that
matters is not \(E[V]\) but \(E[V \mid V \le b]\). Being accepted is bad news about what you just bought.

### Derivation
For \(lo \le b \le hi\) the bid is accepted with probability \(\frac{b - lo}{hi - lo}\), and then \(V\) is
uniform on \([lo, b]\) with mean \(\frac{lo + b}{2}\):

$$\pi(b) = \frac{b - lo}{hi - lo}\left(m\,\frac{lo + b}{2} - b\right).$$

Below \(lo\) the profit is 0. Above \(hi\) the bid is always accepted and \(\pi = m\,\frac{lo+hi}{2} - b\), so
there is never a reason to bid more than \(hi\).

The derivative of \((b - lo)\big(m\frac{lo+b}{2} - b\big)\) is \((m - 2)\,b + lo\).

- \(m < 2\): concave, with its peak at \(b^* = \dfrac{lo}{2 - m}\). Clamp to \([lo, hi]\): it falls below \(lo\)
  when \(m < 1\) (bid \(lo\), which never buys) and can exceed \(hi\) when \(m\) is close to 2.
- \(m \ge 2\): increasing, so bid \(hi\). The exception is \(lo = 0,\ m = 2\), where \(\pi \equiv 0\).

### Sanity checks
- \(lo = 0,\ m = 1.5\): \(\pi(b) = -b^2/4\). The company you get is worth \(b/2\) on average, \(0.75\,b\) to
  you, and you paid \(b\).
- With \(lo = 0\) you need \(m \ge 2\) just to break even, because acceptance halves the expected value.
- \(lo = 1,\ hi = 3,\ m = 1.5\): bid 2, win half the time, receive 2.25 on average: \(\tfrac12 \times 0.25 = 0.125\).

### Usual mistakes
- Valuing the company at \(m\,E[V]\) and bidding anything below that.
- Returning the stationary point without clamping it, or without noticing that for \(m > 2\) it is a minimum.
- Using the conditional mean \((lo+b)/2\) for bids above \(hi\).

### Follow-ups an interviewer asks next
- **Six envelopes hold 2, 4, 8, 16, 32 and 64 dollars; you and a friend get adjacent ones and you see 16.
  Offer to swap?** No. Whoever holds 64 never swaps, so whoever holds 32 could only receive 16 and will not
  swap either, and so on down. Anyone willing to trade with you holds less.
- **What does this say about limit orders?** A resting bid is filled when someone chooses to sell to it, most
  often just before the price falls. Backtests that assume fills at the touch are too optimistic.
- **An auction with many bidders for the same unknown value?** The winner is the one with the highest
  estimate, so shade your bid, and shade more the more bidders there are.
