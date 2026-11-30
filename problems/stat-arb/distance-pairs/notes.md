### The idea
Two stocks that move together have normalised paths that stay close, so the sum of squared gaps is a cheap
similarity score. The distance method (the one behind the classic academic pairs study of Gatev, Goetzmann and
Rouwenhorst) ranks every pair in the universe by this score in a formation period and trades the closest ones in
the next period: when the gap opens by more than a few formation-period standard deviations, short the leader and
buy the laggard, and wait for the paths to cross again.

### Derivation
- Normalising: \(n_t = P_t / P_0 = \prod_{s \le t}(1 + r_s)\). Multiplying a whole path by a constant (a split, a
  different share class) leaves it unchanged, which is the point.
- Distance: \(\mathrm{SSD} = \sum_t d_t^2 = n\,(\bar d^2 + \sigma_d^2)\), so it penalises both a persistent drift
  between the two (\(\bar d\)) and a wide but mean-zero gap (\(\sigma_d\)). It is symmetric and zero only for paths
  that are scaled copies.
- Ranking: \(N(N-1)/2\) pairs, each \(O(n)\). Sort the triples \((\mathrm{SSD}, i, j)\): the tuple order is the tie
  rule.
- Trading: \(\sigma\) is fixed from formation; each step is a three-state machine.

### Sanity checks
- \(A, B\) in the example: gaps \(0, 0.05, 0.05, 0\), so \(\mathrm{SSD} = 0.005\).
- Two flat stocks are at distance 0 from each other; a flat stock and a random walk are not.
- A stock and its double (every price times 2) are at distance 0, so they tie with each other's partners.

### Usual mistakes
- Comparing raw prices: a $10 stock and a $200 stock are never "close".
- Forgetting that the selection is an \(N^2\) search. With 3,000 stocks there are about 4.5 million pairs; the
  top 20 by SSD are partly selected for luck, and their out-of-sample spread is wider than in formation.
- Using the trading period to compute \(\sigma\) (look-ahead).
- Opening a new position on the bar that closes one, or closing only at an exact zero rather than at a crossing.

### Follow-ups an interviewer asks next
- *Why does the minimum-SSD pair often trade badly?* The smallest SSD favours pairs whose gap barely moves, so the
  band \(2\sigma\) is tiny and costs eat the profit; distance ranks similarity, not mean-reversion speed.
- *What would you use instead?* A cointegration test on the spread with a fitted hedge ratio (see "Engle and
  Granger"), or the half-life of the gap, with a multiple-testing correction for the number of pairs tried.
- *Dollar-neutral?* One dollar long, one dollar short at entry, but not beta-neutral, and the dollar balance drifts
  as the legs move.
