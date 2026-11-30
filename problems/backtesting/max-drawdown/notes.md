### The idea
For a given trough, the worst peak to measure from is simply the highest equity at or before it. So you never
need to compare pairs: carry the running peak forward and look at how far below it you are right now.

### Derivation
By definition the maximum drawdown is a maximum over all pairs \(s \le t\):

$$\text{MDD} = \max_{s \le t}\left(1 - \frac{E_t}{E_s}\right) = \max_t \left(1 - \frac{E_t}{H_t}\right), \qquad H_t = \max_{s \le t} E_s,$$

because for fixed \(t\) the ratio \(E_t / E_s\) is smallest when \(E_s\) is largest. One pass does it:

$$E \leftarrow E(1 + r_t), \qquad H \leftarrow \max(H, E), \qquad \text{MDD} \leftarrow \max\!\big(\text{MDD},\ 1 - E/H\big).$$

Time under water is a counter in the same loop: add one while \(E < H\), reset to zero when \(E \ge H\), and keep
the largest value. The PnL version replaces the product by a running sum and the ratio by the difference
\(H - C\). In log space the two agree: with \(L_t = \sum \log(1 + r)\), \(\text{MDD} = 1 - e^{-\max_t (\max_{s \le t} L_s - L_t)}\).

### Sanity checks
- The returns +50%, -20%, +10%, -30% end at 0.924 in any order, but the drawdown is 0.384 in that order and 0.44
  with the losses first. Total return is a product, so it commutes; a drawdown is a statement about the path.
- Drawdown grows with the length of the record. For a driftless walk with per-period volatility \(\sigma\) the
  expected maximum drawdown is about \(1.25\,\sigma\sqrt{T}\); with positive drift it still grows, like \(\log T\).
  A ten-year backtest should show a deeper drawdown than a two-year one with the same Sharpe.
- Calmar ratio = annualised return / maximum drawdown. It is built on one extreme observation, so it is noisy.

### Usual mistakes
- (Global max - global min) / global max: the minimum may come before the maximum.
- Forgetting that the starting capital is a peak, so a strategy that loses from day one shows no drawdown.
- Summing returns when the question asks for a compounded curve (or the reverse for dollar PnL).
- An \(O(n^2)\) scan over pairs.
- Counting the period that gets back to the peak as under water.

### Follow-ups an interviewer asks next
- Does doubling leverage double the drawdown? (In PnL space yes; on a compounded curve only approximately.)
- How would you compare drawdowns of strategies with different volatility? (Quote them in units of \(\sigma\), or
  compare with the drawdown distribution a random walk with the same Sharpe would give.)
- How deep a drawdown should a Sharpe 1 strategy expect over ten years? (About 1.8 annual standard deviations on
  average, and close to 3 in the worst 5% of paths. Judge a live drawdown against that distribution.)
- Streaming version? (State is just the equity, the peak and the worst value so far: \(O(1)\) memory.)
