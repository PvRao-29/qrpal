### The idea
Every number in a backtest has two timestamps: when it refers to and when you could have known it. A signal
computed from the close of period \(t\) can only decide the position that earns the return of period \(t+1\).
Shift it by one bar too few and the strategy is trading on its own answer.

### Derivation
Positions are \(p_t = \operatorname{sign}(s_{t-\ell})\) for \(t \ge \ell\) and 0 before. Define

$$G = \sum_t p_t r_t \ \ (\text{gross PnL}), \qquad V = \sum_t |p_t - p_{t-1}| \ \ (\text{units traded},\ p_{-1} = 0).$$

Net PnL at cost \(c\) per unit is \(G - cV\), a straight line in \(c\), so

$$\text{turnover} = \frac{V}{n}, \qquad c_{\text{break-even}} = \frac{G}{V}.$$

Entering from flat trades 1 unit and a long-to-short flip trades 2. With \(V = 0\) there is no break-even cost.

### Sanity checks
- If the signal is today's return and \(\ell = 0\), the PnL is \(\sum |r_t|\): the strategy never loses. Perfect
  foresight of the daily sign of a Gaussian return has an annualised Sharpe of
  \(\sqrt{2/\pi}\,/\sqrt{1 - 2/\pi} \times \sqrt{252} \approx 21\). Even a small leak therefore buys several
  points of Sharpe.
- The same signal with \(\ell = 1\) is a one-day momentum rule. On the mean-reverting example it loses in every
  period, and its break-even cost is negative.
- The break-even cost is the number to compare with the half-spread plus fees. A fast signal with a break-even
  of 0.5 basis points is not a strategy in a market with a 1 basis point half-spread.

### Usual mistakes
- Shifting the wrong series, or the wrong way. Write out \(t = 0, 1, 2\) by hand before trusting the code.
- Indicators that use today's close (a moving average through \(T\)) paired with a fill at today's close.
- Charging costs on the position instead of the change, forgetting the first entry, or counting a flip as 1 unit.
- Treating a zero signal as long.

### Follow-ups an interviewer asks next
- The first backtest shows a Sharpe of 5. What do you do? (Assume a bug. Lag the signal one more bar: real alpha
  decays gradually with the lag, leaked information disappears at once.)
- Same close or next open? (A signal that needs the close cannot be filled at that close. Fast reversal signals
  can lose most of their return when the fill moves to the next open.)
- Where else does the future leak in? (Survivorship in the universe, restated fundamentals, index membership as of
  today, parameters or scaling fitted on the full sample.)
- How does cost change the optimal speed? (Net PnL is \(G - cV\); smoothing the signal lowers \(V\) faster than
  \(G\), so the best lookback lengthens as costs rise.)
