## Why this matters
Every research idea ends in a backtest, and most backtests are wrong in a flattering direction. A backtest is a
historical simulation, not an experiment: you cannot rerun history with different luck, so it proves nothing.
What it can do is discard bad ideas and tell you about turnover, sensitivity to costs, sizing and behaviour in
particular episodes. The skill is producing numbers you would still believe after a hostile colleague has
checked them.

## From zero

**The loop.** At the close of period \(t\) you compute a signal. You can only act on it afterwards, so it sets the
position for period \(t + 1\), and that position earns the **next** return:

$$\text{pnl}_{t+1} = \text{position}_{t+1} \times r_{t+1} - \text{cost} \times |\text{position}_{t+1} - \text{position}_t|.$$

Costs are paid on **changes** of position. Example: returns of 1%, -2%, 3%, -1% and signals +, +, - at the first
three closes. The positions for periods 2 to 4 are +1, +1, -1, the gross PnL is \(-2\% + 3\% + 1\% = 2\%\), and the
trades are 1, 0 and 2 units (a flip trades twice). At 10 basis points per unit, costs take 0.3%.

**Returns and compounding.** The simple return is \(r = P_1/P_0 - 1\); the log return is \(\log(P_1/P_0)\). Simple
returns add across assets, log returns add across time. Reinvested capital compounds, \(E_T = \prod_t (1 + r_t)\):
+50% then -50% leaves 0.75. A position of fixed size does not compound; its PnL adds. To annualise with \(P\)
periods a year, multiply a mean by \(P\) and a standard deviation by \(\sqrt{P}\). The growth rate is
\(E_T^{P/T} - 1\) and is roughly \(\text{mean} - \tfrac12\text{variance}\): a mean of 1% with a standard deviation of
5% compounds at about 0.875%.

**Sharpe ratio and its error.** \(\text{SR} = \bar r / s\) on excess returns, with the sample standard deviation
(\(n - 1\)), times \(\sqrt{P}\) to annualise. The t-statistic of the mean is the per-period Sharpe times \(\sqrt{T}\),
which equals the annual Sharpe times \(\sqrt{\text{years}}\). The estimate's standard error is about
\(\sqrt{(1 + \text{SR}^2/2)/T}\) per period, or simply \(1/\sqrt{\text{years}}\) for the annualised number. A Sharpe
of 1 measured over 4 years is \(1 \pm 0.5\). The Sharpe ratio says nothing about the tails.

**Drawdown.** The fall from the running peak of the equity curve, \(1 - E_t / \max_{s \le t} E_s\). It depends on
the order of the returns, and the worst one grows with the length of the record.

**Bets.** With hit rate \(p\), average win \(W\) and average loss \(L\), the expectancy per bet is \(pW - (1-p)L\).
A 40% hit rate is fine if winners are three times the losers. Independent bets add means and variances, so the
Sharpe ratio grows with the square root of their number.

**The seven sins, and how to catch each.**
1. *Survivorship*: the universe is today's survivors. Check that the universe on each date includes names that
   were later delisted.
2. *Look-ahead*: using data that did not exist yet (same-bar closes, restated figures, full-sample scaling). Lag
   the signal one more bar: real alpha decays gradually, a leak vanishes.
3. *Storytelling*: an explanation invented after seeing the result. Ask what was written down before the test.
4. *Data snooping*: tuning on the test set. Count the trials, and keep a final sample that is touched once.
5. *Transaction costs*: report turnover and the break-even cost, and rerun with costs doubled.
6. *Outliers*: remove the best few days and see what is left.
7. *Shorting*: split PnL into longs and shorts, charge borrow, drop names that could not be borrowed.

**In-sample and out-of-sample.** Fit on one part of the data, judge on another. *Walk-forward* fits on a past
window, tests on the next block, then rolls forward: nothing from the future reaches the model, but you get a
single path. *K-fold* tests every block and trains on both sides of it. In a time series that leaks: a label
such as a 5-day forward return overlaps the labels next to it, so near-copies of test observations sit in the
training set. The fix is to *purge* training observations whose labels overlap the test block and to *embargo*
a few more after it.

**Multiple testing.** Try \(N\) variants and keep the best, and you have taken a maximum of noisy numbers, which
is biased upwards even when nothing has an edge. Twenty independent tests at the 5% level produce at least one
false positive with probability \(1 - 0.95^{20} = 64\%\). The bar rises with \(N\), so \(N\) must be recorded,
discarded variants included. A Sharpe ratio without its number of trials cannot be interpreted.

**Sizing.** Kelly sizing picks the fraction of capital that maximises the expected log of wealth, the long-run
growth rate. Growth is a hump in the bet size: it rises, peaks, falls back to zero at about twice the peak and is
negative beyond. The edge is only an estimate and over-betting costs more than under-betting, so people bet a
fraction of Kelly, often half.

## The moves
1. **Draw the timeline**: when is each number known, at what price does it trade, which return does it earn?
2. **Test the backtester on known answers**: a signal that peeks must never lose; a random one must make
   nothing before costs.
3. **Go net of costs from the start**, and report turnover and the break-even cost.
4. **Turn the Sharpe into a t-statistic and a standard error** before getting excited.
5. **Count the trials** and judge the winner against the best that luck would produce.
6. **Look past the summary**: the curve, the drawdowns, PnL by year and by side, the result without the best
   days.
7. **Size last**, with a fraction of what the estimates suggest.

## Worked example
A colleague shows a daily strategy over 2 years (504 days): mean return 0.12% a day, standard deviation 1.0%,
before costs. It was the best of 20 parameter settings and trades its whole book once a day at about 3 basis
points.

- Sharpe: \(0.12\) per day, \(0.12\sqrt{252} = 1.90\) a year. t-statistic \(0.12\sqrt{504} = 2.69\).
- Error: about \(1/\sqrt{2} = 0.71\), so the estimate is \(1.9 \pm 0.7\).
- Costs: 0.03% a day leaves a mean of 0.09%, a Sharpe of 1.43 and \(t = 2.02\). The break-even cost is 12 basis
  points.
- Selection: the best of 20 strategies with no edge shows a t-statistic of about 1.87 on average.

A net \(t\) of 2.02 against 1.87 from luck alone is not evidence. Ask for the lagged version, an untouched
sample and the PnL by year.

## Common traps
- **A Sharpe of 4 on the first try** is a bug until proven otherwise.
- **Annualising with \(\sqrt{P}\)** assumes uncorrelated returns; smoothed marks inflate the result.
- **Summing returns** when capital compounds, or compounding when the position is a fixed size.
- **Counting trades as bets**: ten fills on one signal are one decision.
- **Fixing a backtest with a stop-loss** chosen after seeing the losses: one more fitted parameter.
- **Reading out-of-sample results, then changing the model**: the sample is now in-sample.

## Reading plan
1. Palomar, Backtesting Portfolios, section "Backtesting and Its Dangers": backtesting vs. experiments, the
   seven sins, "Even if your backtest is flawless, it is probably wrong", backtesting overfitting,
   recommendations.
2. Max Dama on Automated Trading, §5.3 (Pitfalls): timetravel, survivorship bias, adverse selection,
   instantaneous communication, transaction costs. Then §5.2 (Simulators) and §5.4 (Optimization).
3. Palomar, section "Backtesting with Historical Market Data": vanilla, walk-forward, k-fold cross-validation,
   purging and embargo, multiple randomized backtesting.
4. Palomar, section "Backtesting Statistics": general characteristics, performance, runs statistics,
   implementation shortfall, efficiency statistics.
5. Max Dama, §6.1 (Single Strategy Allocation) and §6.2 (Multiple Strategies), then §6.3 (Portfolio Allocation
   Summary) and the extras §6.4 and §6.5.
6. Max Dama, §4.10 (Checklist) and §7.6 (Practical Transaction Costs).
7. Zhou, ch. 6.4 (Other Finance Questions): Portfolio optimization, Value at risk.

Then work the problems in order, and run this topic's drills until the level-3 cards stop surprising you.
