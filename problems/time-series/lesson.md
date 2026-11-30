## Why this matters
Almost everything a quant researcher touches arrives in time order: prices, returns, signals, fills. The job is to
turn a noisy series into a forecast, and that takes four things: a model of persistence (how much of today
survives into tomorrow), a way to smooth and normalise using only the past, estimators cheap enough to update on
every tick, and a yardstick for whether the result predicts anything. Get the time index wrong anywhere and the
backtest shows profits that never existed.

## From zero

**Series, lags, stationarity.** A time series is a sequence of random variables \(Y_1, Y_2, \dots\). Its
*autocovariance* at lag \(h\) is \(\gamma_h = \mathrm{Cov}(Y_t, Y_{t+h})\), and its *autocorrelation* is
\(\rho_h = \gamma_h / \gamma_0\), where \(\gamma_0\) is the variance. The series is (weakly) *stationary* if its
mean, its variance and every \(\gamma_h\) are the same at every date \(t\). Stationarity is what allows you to learn
from a single history: averages over time stand in for averages over the worlds that might have happened.

**White noise.** Independent shocks \(\varepsilon_t\) with mean 0 and variance \(\sigma^2\). It is stationary with
\(\rho_h = 0\) for every \(h \ge 1\): nothing in the past helps forecast the next value.

**Random walk.** \(S_t = S_{t-1} + \varepsilon_t\). Unrolled, \(S_t = S_0 + \varepsilon_1 + \dots + \varepsilon_t\), so
\(\mathrm{Var}(S_t) = t\,\sigma^2\) grows without bound: not stationary, and every shock is permanent. With a daily
\(\sigma\) of 1%, the standard deviation after 100 days is 10%. Prices behave roughly like this, which is why we
model returns (the differences) rather than prices.

**Returns and timestamps.** The simple return of period \(t\) is \(R_t = P_t/P_{t-1} - 1\); the log return is
\(\ln(P_t/P_{t-1})\). Over several periods simple returns compound and log returns add. Store every number at the
time it becomes known: \(R_t\) at \(t\). A signal formed at \(t\) is scored against the return that comes after it.

**AR(1).** \(Y_t = c + \phi\,Y_{t-1} + \varepsilon_t\): keep a fraction \(\phi\) of yesterday, add a constant and a
fresh shock. If \(|\phi| < 1\), old shocks fade and the series is stationary, so the mean is the same on both sides
of the equation. Take \(c = 1\), \(\phi = 0.5\), \(\sigma = 1\): \(\mu = 1 + 0.5\,\mu\) gives \(\mu = 2\). The shock
is independent of the past, so variances add: \(v = 0.25\,v + 1\) gives \(v = 4/3\). A gap between the series and
its mean is expected to halve at each step, so values one step apart have correlation 0.5, two steps apart 0.25,
and so on. \(\phi = 0\) is white noise around \(c\); \(\phi = 1\) is the random walk.

**Smoothing.** A simple moving average of the last \(N\) values gives each of them weight \(1/N\) and reacts with an
average delay of \((N-1)/2\) steps. The exponential moving average (EMA) stores one number and moves it a fraction
\(\alpha\) toward each new value: \(e_t = e_{t-1} + \alpha\,(x_t - e_{t-1})\). With \(\alpha = 0.25\), starting at
\(e_0 = 4\) and then seeing 8 and 6: \(e_1 = 4 + 0.25 \cdot 4 = 5\) and \(e_2 = 5 + 0.25 \cdot 1 = 5.25\).
Substituting the recursion into itself shows that the weights on \(x_t, x_{t-1}, x_{t-2}, \dots\) are
\(\alpha, \alpha(1-\alpha), \alpha(1-\alpha)^2, \dots\): geometric, and summing to 1. A small \(\alpha\) means long
memory, less noise and more lag.

**Online estimators.** An EMA of \(x\) estimates a mean, an EMA of \(x^2\) a second moment, an EMA of \(xy\) a
cross moment. From those come variances, covariances and regression slopes that update in \(O(1)\) per
observation, need no stored history, and cannot touch data from the future.

**Variance of a sum.** \(\mathrm{Var}(a + b) = \mathrm{Var}(a) + \mathrm{Var}(b) + 2\,\mathrm{Cov}(a, b)\). If two
consecutive returns each have variance \(v\) and correlation \(\rho\), the two-period return has variance
\(2v(1 + \rho)\), not \(2v\). Uncorrelated returns are the case in which variance grows in proportion to time
and volatility in proportion to \(\sqrt{\text{time}}\).

**Normalising.** A z-score, \((x_t - \text{mean})/\text{sd}\), says how unusual today's value is against a reference
window. In research that window must end at \(t\).

**Scoring a signal.** The information coefficient (IC) is the correlation between a signal and the return over
the *following* period. When there is no relationship, the sample correlation of \(n\) pairs has a standard error
of about \(1/\sqrt{n}\). So an IC of 0.03 measured on 10,000 pairs is three standard errors from zero; on 400
pairs it is noise.

## The moves
1. **Use stationarity on both sides.** Write the recursion, take the mean (or the variance, or the covariance with
   a lagged value) of both sides, and solve for the unknown that appears twice.
2. **Unroll the recursion.** Substituting a recursion into itself turns it into a weighted sum of past inputs. The
   weights tell you the memory, the lag and how one shock dies away.
3. **Expand a variance into covariances.** For a sum of \(k\) terms, picture the \(k \times k\) table of
   covariances and count how many entries sit at each lag.
4. **Make it a running computation.** Ask which running totals a statistic depends on, and update those as data
   arrives instead of recomputing from scratch.
5. **Timestamp everything.** For each number in a formula, ask when it was known. A signal at \(t\) may only be
   compared with returns after \(t\), and normalised with data up to \(t\).
6. **Test the limits.** \(\phi = 0\) and \(\phi \to 1\), \(\alpha = 1\), a window as long as the sample, a constant
   series. A formula that survives these is usually right.

## Worked example
**Smoothing white noise.** A raw signal \(x_t\) is white noise with variance \(\sigma^2\). You smooth it with an
EMA. What are the variance and the autocorrelation of the smoothed series?

Write the EMA as \(e_t = (1-\alpha)\,e_{t-1} + \alpha\,x_t\). That is an AR(1) with coefficient \(1 - \alpha\), no
constant, and a shock \(\alpha x_t\) of variance \(\alpha^2\sigma^2\). Move 1, variance of both sides (\(x_t\) is
independent of \(e_{t-1}\)):

$$v = (1-\alpha)^2\,v + \alpha^2\sigma^2 \quad\Longrightarrow\quad v = \frac{\alpha^2\sigma^2}{1-(1-\alpha)^2} = \frac{\alpha}{2-\alpha}\,\sigma^2 .$$

For the autocovariance, multiply \(e_t\) by \(e_{t-1}\) and take expectations: \(\gamma_1 = (1-\alpha)\,v\).
Repeating, \(\rho_h = (1-\alpha)^h\).

With \(\alpha = 0.1\) the variance falls to \(\sigma^2/19\), so the noise is cut by a factor of about 4.4 in
standard-deviation terms. But the lag-1 autocorrelation is now 0.9, although the input had none. Two lessons:
smoothing does not create information, it trades noise for lag; and a smoothed series *looks* persistent, so
treating its consecutive values as separate observations overstates the evidence you have.

## Common traps
- **Look-ahead.** Centred windows, z-scores that use the full-sample mean and standard deviation, a regression
  fitted on all the data and then "tested" on part of it. Each one uses the future.
- **Levels versus changes.** Prices are close to random walks, so means, variances and correlations of price
  levels are not stable. Work with returns, or with a spread you have reason to believe is stationary.
- **Root-time scaling.** Multiplying daily volatility by \(\sqrt{252}\) assumes uncorrelated returns. Momentum or
  smoothed marks make the true risk larger; bid-ask bounce makes it smaller.
- **Overlapping windows.** Five-day returns sampled daily share four days with their neighbours and are
  autocorrelated by construction.
- **Persistence in short samples.** Estimated mean reversion looks stronger than it is when the sample is short,
  and testing against "this is a random walk" needs its own critical values.
- **Warm-up.** An EMA or a rolling window is unreliable until it has seen enough data. Decide how the first values
  are initialised, and say so.

## Reading plan
1. Max Dama on Automated Trading, §4.8 (Toolbox): read "Normalization", "EMA Smoothing" and "Fast Online
   Algorithms" first, then "Regression" and "Trim Outliers".
2. Bester, An Interview Primer for Quantitative Finance, question 18 and its answer: the mean and variance of an
   AR(1) derived two ways (the stationarity shortcut and the full expansion). Then appendix C for the ARMA and
   GARCH definitions.
3. Max Dama, §5.2 (Simulators), the "Correlation" paragraph on lagged correlation and the information horizon;
   then §5.3 (Pitfalls), "Timetravel".
4. Palomar, Backtesting Portfolios: the look-ahead item of "The Seven Sins of Quantitative Investing", and the
   slide defining the Sharpe ratio and its annualisation, which states the i.i.d. assumption.
5. Max Dama, §6.2 (Multiple Strategies), "Spurious Correlation": how large a correlation has to be before it
   means anything at a given sample size.
6. MIT Quant Bible, §5.1: the remark on Pearson versus Spearman rank correlation.

Then do the three Easy problems, and run this topic's drills until the level-3 cards stop surprising you.
