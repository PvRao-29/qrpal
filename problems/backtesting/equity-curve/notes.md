### The idea
There are two ways to keep score. If the stake is a **fraction of the account** and gains are reinvested, each
period multiplies the equity by \(1 + r_t\). If the stake is a **fixed number of units**, each period adds
position times price change. Know which one you are in before you write a line of code.

### Derivation
Compounding gives a product:

$$E_n = \prod_{t=1}^{n} (1 + r_t), \qquad \text{total return} = E_n - 1.$$

A record of \(n\) returns at \(P\) periods per year lasts \(n/P\) years. The constant annual rate \(g\) with the
same end point satisfies \((1 + g)^{n/P} = E_n\), so

$$\text{CAGR} = E_n^{\,P/n} - 1.$$

In logs the product is a sum, \(\log E_n = \sum_t \log(1 + r_t)\), and the CAGR is the exponential of the average
log return per year, minus one. Unit accounting never multiplies:

$$\text{pnl}_t = q_t\,(p_{t+1} - p_t), \qquad \text{total} = \sum_t \text{pnl}_t.$$

### Sanity checks
- \(+50\%\) then \(-50\%\) ends at 0.75, not 1. \(+100\%\) then \(-50\%\) is flat. A loss of \(x\) needs a gain of
  \(x/(1-x)\) to recover: 50% down needs 100% up.
- The example's returns sum to 0.15 but compound to 0.08108. The gap is the volatility drag, about half the sum
  of squared returns.
- 1% a month is 12.68% a year, not 12%. The rule of 72: at \(g\)% a year, money doubles in about \(72/g\) years.
- Reordering the returns leaves \(E_n\) and the CAGR unchanged (a product commutes) but changes the drawdown.

### Usual mistakes
- Summing simple returns and calling it the total return, or annualising with \(\bar r \times P\) and calling it
  the CAGR. \(\bar r P\) is the arithmetic annual return: the right input for a Sharpe ratio, the wrong number
  for "what did the account do".
- Using the exponent \(n/P\) instead of \(P/n\), or assuming the record is exactly one year long.
- Putting the starting 1.0 into the curve, so every index is shifted by one.
- Pairing `positions[t]` with the move that ends at `prices[t]`: the position has to be on **before** the move.

### Follow-ups an interviewer asks next
- When do you add and when do you compound? (Add when the risk taken does not depend on past PnL: a desk with a
  fixed limit, a futures position in contracts. Compound when capital is reinvested: a fund's NAV.)
- Why are log returns convenient? (They add across time, so a multi-period log return is a sum, and the CAGR is
  the exponential of their annual mean. They do not add across assets; simple returns do.)
- Which mean goes in a Sharpe ratio? (The arithmetic mean of per-period returns. The geometric mean is what an
  investor compounds at, and it is lower by about half the variance.)
- A strategy's CAGR is positive but it once returned \(-100\%\). What is the CAGR? (Undefined: nothing was left
  to grow.)
