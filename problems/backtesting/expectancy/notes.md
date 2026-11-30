### The idea
How often a strategy wins tells you nothing until you know how much it wins and loses. One bet is a two-point
random variable, so its mean and variance are one line each, and a year of independent bets is a sum whose mean
and variance both grow in proportion to the number of bets.

### Derivation
Let \(W\) and \(L\) be the win and loss sizes and \(q = 1 - p\). One bet \(X\) has

$$E[X] = pW - qL, \qquad E[X] = 0 \iff p^* = \frac{L}{W + L}.$$

\(X\) takes two values a distance \(W + L\) apart, so it is \((W + L)\) times a Bernoulli(\(p\)) variable plus a
constant, and

$$\operatorname{Var}[X] = pq\,(W + L)^2, \qquad \text{SR}_{\text{bet}} = \frac{pW - qL}{(W + L)\sqrt{pq}} = \frac{p - p^*}{\sqrt{p(1-p)}}.$$

The last form says the per-bet Sharpe ratio is the hit rate's margin over break-even, measured in standard
deviations of a single coin flip. For \(N\) independent bets the mean is \(N E[X]\) and the variance
\(N \operatorname{Var}[X]\):

$$\text{SR}_{\text{year}} = \text{SR}_{\text{bet}}\,\sqrt{N}.$$

### Sanity checks
- 40% hit rate with 3-to-1 winners: break-even is 25%, expectancy \(+0.6\) per unit risked, Sharpe 0.31 per
  bet. Trend following looks like this.
- 90% hit rate with 10-to-1 losers: break-even is 90.9%, so it loses. Selling tail risk looks like this.
- 51% at even money has a per-bet Sharpe of only 0.02, but 10,000 independent bets a year turn it into 2.0. A
  55% edge used 100 times a year gives 1.0. Breadth counts as much as edge.
- The size of the bets cancels: doubling \(W\) and \(L\) changes the expectancy and not the Sharpe ratio.

### Usual mistakes
- Treating a hit rate above 50% as an edge, or a hit rate below 50% as a flaw.
- Writing the break-even as \(W/(W + L)\): check it against \(W \gg L\), where you can afford to win rarely.
- Using \(\sqrt{pW^2 + qL^2}\) as the standard deviation. That is the root mean square, not the deviation
  from the mean.
- Multiplying the Sharpe ratio by \(N\) instead of \(\sqrt{N}\), or counting correlated trades as independent
  bets. Ten fills in one name on one signal are one bet.

### Follow-ups an interviewer asks next
- What if the bets are correlated? (With pairwise correlation \(\rho\) the variance of the sum is
  \(N\sigma^2(1 + (N-1)\rho)\): the Sharpe ratio stops growing at \(\text{SR}_{\text{bet}}/\sqrt{\rho}\).)
- How many bets to be sure the edge is real? (The t-statistic is \(\text{SR}_{\text{bet}}\sqrt{N}\): a per-bet
  Sharpe of 0.1 needs 400 bets for \(t = 2\).)
- Which of two strategies with the same expectancy do you prefer? (The one with the smaller standard deviation
  per bet or with more independent bets; then look at the left tail.)
- How much would you stake on each bet? (That is the Kelly question: it depends on \(p\), \(W\) and \(L\), not on
  the Sharpe ratio alone.)
