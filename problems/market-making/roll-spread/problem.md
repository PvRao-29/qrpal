---
title: Bid-Ask Bounce
difficulty: Medium
order: 8
minutes: 20
tags: microstructure, autocovariance, spread estimation
refs: Roll (1984), A simple implicit measure of the effective bid-ask spread in an efficient market, Journal of Finance 39; Max Dama on Automated Trading, §5.1 (Data: quote data versus trade data)
---
Trades happen at the bid or at the ask, not at the mid. So even when fair value is not moving at all, the
*traded* price hops between two levels, and a hop up tends to be followed by a hop down. That negative
autocorrelation is pure microstructure, and you can run it backwards to estimate the spread from trade prices
alone.

**The model.** The mid price is a constant \(m\) and the spread is \(s\). Each trade happens at \(m + s/2\)
(a buy) or \(m - s/2\) (a sell) with probability 1/2 each, independently of every other trade. Write \(p_t\)
for the price of the \(t\)-th trade and \(d_t = p_t - p_{t-1}\) for the price change.

```
bounce_autocov(spread: float) -> float      # Cov(d_t, d_(t-1)) under the model
roll_spread(prices: list) -> float          # the spread implied by a tape of trade prices
```

`roll_spread` inverts your formula: compute the sample first-order autocovariance \(\hat\gamma\) of the price
changes and return the spread \(s \ge 0\) for which `bounce_autocov(s)` equals \(\hat\gamma\). Use exactly this
estimator. With \(n\) prices \(p_0, \dots, p_{n-1}\) and changes \(d_t = p_t - p_{t-1}\) for \(t = 1, \dots, n-1\),

$$\hat\gamma = \frac{1}{n-2}\sum_{t=2}^{n-1} d_t\, d_{t-1},$$

the plain average of the \(n - 2\) products of consecutive changes. **Do not subtract the mean change** (the
model says it is zero). Return `None` if \(\hat\gamma \ge 0\), when no spread fits, or if there are fewer than 3
prices.

### Example
```
bounce_autocov(1.0)                                            -> -0.25
roll_spread([100.5, 100.5, 99.5, 100.5, 99.5, 99.5, 100.5])    -> 1.26491...   # changes 0, -1, 1, -1, 0, 1
roll_spread([100.5, 99.5, 100.5, 99.5])                        -> 2.0          # perfect alternation
roll_spread([1, 2, 3, 4])                                      -> None         # a trend
```

### Follow-up: when fair value moves too
Now let the mid follow a random walk. Before each trade it moves by an innovation \(u_t\) with mean 0 and
standard deviation `sigma`, independent across trades and independent of the trade directions:

$$p_t = m_t + \tfrac{s}{2}\,q_t, \qquad m_t = m_{t-1} + u_t, \qquad q_t = \pm 1 \text{ with probability } \tfrac12 \text{ each}.$$

```
change_autocorr(spread: float, sigma: float) -> float      # Corr(d_t, d_(t-1))
```

Return `None` when `spread` and `sigma` are both 0 (the price never changes, so the correlation is undefined).

```
change_autocorr(2.0, 0.0)  -> -0.5
change_autocorr(2.0, 1.0)  -> -0.3333...
```

### Constraints
- `spread` \(\ge 0\), `sigma` \(\ge 0\), at most \(10^5\) prices.
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you compute the covariance of two overlapping differences? The trade they share enters with opposite signs.
- Do you see that the bounce covariance does not depend on how volatile the mid is, which is why the estimator
  works on real tapes?
- Do you connect it to microstructure noise: negatively autocorrelated high-frequency returns, and variance
  estimates that are inflated when you sample trade prices too finely?
