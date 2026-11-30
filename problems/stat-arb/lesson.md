## Why this matters
Statistical arbitrage is relative value at scale: instead of predicting where the market goes, you bet that prices
which usually move together will keep doing so, and you hold many small, hedged bets at once. A quant researcher
spends the job building such signals, removing the bets nobody meant to take, deciding how fast to trade them, and
proving the edge is not an artefact of the backtest. Interviews probe exactly those steps.

## From zero

**Spreads and hedge ratios.** A spread is a combination of prices, \(s_t = y_t - \beta x_t\), chosen to cancel what the
two legs share. The minimum-variance \(\beta\) is the regression slope of \(y\) on \(x\). It is not the only candidate:
regressing \(x\) on \(y\) and inverting gives another, and the two differ by a factor \(1/\rho^2\). Which one is right
depends on which leg you believe is measured with noise. Tiny example: if the legs have correlation 0.5, the two
regressions disagree by a factor of 4.

**Stationarity and cointegration.** Prices behave like random walks: shocks never fade, and the variance grows with
time. A spread is only tradable if it is *stationary*: it has a fixed mean and variance, and deviations fade. Two
random walks whose combination is stationary are *cointegrated*. The danger is that two unrelated random walks
often look related in a finite sample (a regression of one on the other gives a "significant" slope most of the
time), so cointegration needs a test with its own critical values, not a t-table.

**Mean reversion in continuous time.** The Ornstein-Uhlenbeck process \(dX = \kappa(\mu - X)dt + \sigma dW\) pulls a
spread toward \(\mu\) at speed \(\kappa\). Its stationary standard deviation is \(\sigma/\sqrt{2\kappa}\): faster reversion
means a narrower spread for the same noise. Example: \(\kappa = 25\) per year and \(\sigma = 0.5\) give a stationary sd of
0.07 and an expected gap that shrinks by a factor \(e^{-25/252} \approx 0.906\) per trading day. Sampled at regular
times, an OU process is a first-order autoregression, which is how you estimate it.

**z-scores.** A trader reads a spread in units of its own variability: \(z = (s_t - m)/\mathrm{sd}\) over a trailing
window. The window must end at \(t\) (no future data), and whether it includes today is a convention that changes the
numbers.

**Neutrality.** A long-short book can still carry the market (if the longs have higher beta than the shorts), a
sector, or a style. Each exposure you want to remove is one linear constraint on the weights, \(\sum_i w_iB_{ik} = 0\).
Removing exposures from an alpha is a projection: what remains is the part of the alpha that no factor explains.

**Cross-sectional signals.** Many stat-arb signals compare stocks on the same day: rank them, buy the top, sell the
bottom. Ranks make a signal robust to outliers; demeaning makes it dollar-neutral. Two ways to ask whether a
characteristic is paid: sort stocks into buckets and look at the spread between the extremes, or regress returns
on the characteristic every period and test the average slope.

**Information coefficient and breadth.** The IC is the correlation between a forecast and the next return; values
of 0.02 to 0.05 are good. The fundamental law says that the information ratio grows like the IC times the square
root of the number of independent bets. A small edge applied to thousands of names is the stat-arb business model.

**Costs.** Every trade pays a spread and moves the price. Costs decide how often you trade (a slow signal can be
traded slowly), how much capital the strategy can take (impact grows faster than linearly with size), and when not
to trade at all.

## The moves
1. **Write the position as a function of data available at the decision time.** Then check every input's
   timestamp.
2. **Turn persistence into numbers.** Fit an AR(1), convert to an OU speed and half-life, and compare with the
   sample length: a half-life of 60 days in two years of data is a handful of observations.
3. **Test, do not eyeball.** Unit roots and cointegration have non-standard null distributions; know the
   critical values or simulate them.
4. **Neutralise by projection.** Regress the alpha on the exposures you want gone and keep the residual; with a
   risk model, weight the regression.
5. **Combine forecasts by regression.** The best linear combination of signals uses the inverse of their
   correlation matrix, not their ICs alone.
6. **Optimise rates, not totals.** Profit per unit of time (or per dollar of capital) has an interior optimum when a
   fixed cost or a convex cost is involved; set the derivative of the rate to zero.
7. **Use renewal arguments and linearity.** A repeating trade's long-run rate is profit per cycle over expected
   cycle length; an expected overlap is a sum of probabilities.
8. **Exploit structure in a dynamic program.** Concavity in the position turns "search every target" into "trade to
   the edge of a band".

## Worked example
A spread follows an AR(1) around zero with \(\phi = 0.9\) per day and stationary standard deviation \(\sigma_s = 2\).
It is at \(-2\sigma_s = -4\) today. You buy one unit and plan to hold \(h\) days. What do you expect to make, and how
does the answer depend on \(h\)?

The expected spread after \(h\) days is \(\phi^h \cdot (-4)\), so the expected gain is \(4(1 - \phi^h)\): 0.40 after one
day, 1.64 after five, 2.61 after ten, approaching 4 slowly. The expected gain per day held is \(4(1 - \phi^h)/h\):
0.40, 0.33, 0.26, falling as \(h\) grows, because the remaining gap shrinks geometrically. The half-life is
\(\ln 2/(-\ln 0.9) = 6.6\) days: after one half-life you have captured half the expected move, 2.0.

Now charge a round-trip cost of 0.5. Holding one day nets \(-0.10\); three days net 0.58, or 0.19 a day; six days
net 1.37, or 0.23 a day; ten days net 2.11, or 0.21 a day; twenty days net 3.01, or 0.15 a day. Per day the net
rises, peaks at six days, and falls. The cost turned "hold as briefly as possible" into an interior optimum, and the optimum is
where the expected gain of one more day equals the average net gain per day so far. Three lessons carry over to
the problems: express profit as a rate, put the cost in, and look for the point where marginal equals average.

## Common traps
- **Look-ahead.** A hedge ratio, a mean or a standard deviation estimated on the full sample and used inside it.
- **Spurious relationships.** Two random walks regressed on each other, or a "cointegrated" pair chosen from
  thousands tried and tested at 5%.
- **Wrong null distribution.** Comparing a Dickey-Fuller or Engle-Granger statistic with \(-1.65\).
- **Neutral to the wrong thing.** Dollar-neutral is not beta-neutral; neutralising an alpha and then scaling it by
  risk can undo the neutrality.
- **Ignoring estimation error.** Combination weights from an inverted correlation matrix of estimated ICs, and
  half-lives from short samples, are noisy and biased.
- **Optimising totals instead of rates.** Profit per trade is maximised by never trading; dollar P&L at capacity is
  not the best return on capital.
- **Fine sampling of asynchronous prices.** Correlations computed from seconds-apart samples of stocks that trade
  at different times shrink toward zero.

## Reading plan
1. In this app, re-read the Time Series lesson (AR(1), half-life, z-scores, pairs and cointegration) and solve
   "Fitting an AR(1)" and "Pairs Spread" there.
2. The Regression lesson's sections on OLS and on measurement error (why the slope attenuates), then this topic's
   easy problems in order: distance, hedge ratios, z-score conventions, half-life, neutrality, ranks.
3. The Statistics material on t-statistics and multiple testing, then "Engle and Granger" and "Johansen for a Pair".
4. "OU by Maximum Likelihood" and "How Wide to Set the Bands", which build on each other.
5. The cross-sectional block: "Neutralising Against Factors", "Combining Signals", "Fama and MacBeth", "Top Minus
   Bottom", "The Transfer Coefficient".
6. The cost block: "Alpha Decay and the Holding Period", "Smoothing Against Turnover", "Capacity Under Square-Root
   Impact", and finally "The No-Trade Band".
7. The high-frequency pair: "Covariance from Asynchronous Trades", then "The Epps Effect".
