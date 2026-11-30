### The idea
A backtest is bookkeeping on a timeline. Each period has three instants in a fixed order: the signal you are
allowed to see, the price you trade at, and the price move you then earn. Write those down as indices once, and
the loop is a few lines. Almost every wrong backtest has one of the three in the wrong place.

### Derivation
Put the timeline on paper before coding. Period \(t\) runs from `prices[t]` to `prices[t + 1]`:

| instant | what happens | index |
|---|---|---|
| start of period \(t\) | latest usable signal | `signal[t - lag]`, complete at `prices[t - lag + 1]` |
| start of period \(t\) | trade from \(q_{t-1}\) to \(q_t\) | at `prices[t]` |
| during period \(t\) | earn \(q_t \times\) move | `prices[t + 1] - prices[t]` |
| after period \(n - 1\) | trade from \(q_{n-1}\) to 0 | at `prices[n]` |

The signal is usable only if \(t - \text{lag} + 1 \le t\), that is \(\text{lag} \ge 1\). Carry one piece of state,
the previous position, and for each period:

$$q_t = \operatorname{sign}(s_{t-\text{lag}})\,M, \qquad \Delta_t = |q_t - q_{t-1}|, \qquad c_t = \Delta_t\,p_t\,\frac{b}{10^4} + f\cdot\mathbf{1}[\Delta_t > 0], \qquad \text{pnl}_t = q_t\,(p_{t+1} - p_t) - c_t.$$

Then one more trade of \(|q_{n-1}|\) at \(p_n\), charged to the last period. Turnover is \(\sum \Delta_t p_t\) plus
the close-out notional, the trade count is the number of non-zero \(\Delta\), and the drawdown and Sharpe ratio
are one more pass over the PnL list (running sum, running peak starting at 0; mean over sample sd).

**An independent check.** Replay the same orders through a cash account: buying \(x\) units at \(p\) lowers cash
by \(xp\) plus fees, and the equity at the end of a period is cash plus holdings marked at the closing price. The
change in equity must equal \(\text{pnl}_t\) for every \(t\). The two computations share no formula, so agreement
on random inputs is strong evidence for both.

### Sanity checks
- **A signal that peeks.** Let the signal be each period's own price change. With `lag = 0` the PnL is
  \(M\sum|p_{t+1} - p_t|\) and never negative. With `lag = 1` it is a momentum rule and, on the zigzag example,
  loses in four periods out of five. If your backtester cannot reproduce both, the lag is wrong.
- **Always long.** One entry, one exit, and a gross PnL of \(M(p_n - p_{\text{entry}})\): 2 trades however long
  the record.
- **Accounting identity.** Total PnL equals gross PnL minus \(b/10^4 \times\) turnover minus \(f \times\) trades.
  In the worked example: \(30 - 4.13 - 3 = 22.87\).
- **Shift test.** With zero costs, raising the lag by one must change the answer. A result that does not
  depend on the lag was not using it.

### Usual mistakes
- Using `signal[t]` for period \(t\), or shifting by `lag + 1`: the off-by-one in either direction.
- Charging costs at `prices[t + 1]` or on the position instead of the change in position.
- Forgetting the close-out, so the last position is never paid for and the trade count is one short.
- Charging the fixed cost every period a position is held, or twice for a flip.
- Treating a zero signal as long, or basis points as percent (\(10^{-4}\), not \(10^{-2}\)).
- Starting the drawdown's running peak at the first cumulative value instead of at 0, or using \(n\) in the
  standard deviation.

### Follow-ups an interviewer asks next
- How would you make fills more realistic? (Trade at the next bar's open or VWAP rather than the close that
  produced the signal, add half the spread, and make impact grow with size relative to volume.)
- What changes with many assets? (Positions and prices become vectors, costs sum over names, and the universe
  itself needs a point-in-time definition, or survivorship bias comes in.)
- Why close out at the end? (Otherwise two strategies that differ only in their final position are compared
  on different amounts of unrealised, unpaid-for PnL.)
- The backtest matches the cash ledger exactly. Is it right? (It is internally consistent. Whether the signal
  timestamps and the fill prices were achievable is a separate question that only the data can answer.)
