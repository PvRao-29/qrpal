### The idea
If prices are a correlated Brownian motion and trades arrive at times unrelated to the prices, then
\(E[\Delta a_i\Delta b_j] = \rho\sigma_a\sigma_b|I_i \cap J_j|\). The intersections of all pairs of intervals partition the
common time span, so summing the products over overlapping pairs adds up exactly the integrated covariance: an
unbiased estimator that uses every trade and never interpolates.

### Derivation
- Overlap of \((t_{i-1}, t_i]\) and \((s_{j-1}, s_j]\): \(\max(t_{i-1}, s_{j-1}) < \min(t_i, s_j)\), i.e. \(t_{i-1} < s_j\) and
  \(s_{j-1} < t_i\).
- Sweep: the \(J_j\) overlapping \(I_i\) are \(j = j_{lo}, \dots, j_{hi}\) with \(j_{lo}\) the first \(j\) whose right end
  exceeds \(t_{i-1}\). As \(i\) grows \(j_{lo}\) never moves back. Each overlapping pair is visited once, and the
  overlapping pairs number at most \(n + m - 1\) (each new pair starts at a new endpoint), so the sweep is
  \(O(n + m)\).
- Telescoping: \(\sum_{j=j_{lo}}^{j_{hi}}\Delta b_j = p^b_{j_{hi}} - p^b_{j_{lo}-1}\), so
  \(\mathrm{HY} = \sum_i\Delta a_i\,(p^b_{j_{hi}(i)} - p^b_{j_{lo}(i)-1})\): each increment of \(a\) is multiplied by the move
  of \(b\) over a window slightly wider than \(I_i\).

### Sanity checks
- Same timestamps: HY is the realised covariance. A series with itself: its realised variance.
- Re-printing a stale quote (an extra trade at an unchanged price) splits an interval without changing anything.
- Example: the previous-tick covariance on a 2 ms grid is 0 although HY is 7: every grid interval has one series
  moving and the other stale.

### Usual mistakes
- Treating touching intervals as overlapping (double counting at shared endpoints), or closed intervals.
- An \(O(nm)\) double loop: a busy minute has tens of thousands of prints.
- Using simple returns over very short intervals and calling them log returns (harmless here, but not in general).
- Forgetting that HY is not guaranteed positive semidefinite across many assets.

### Follow-ups an interviewer asks next
- *What about microstructure noise?* Bid-ask bounce adds noise to every increment; HY stays unbiased for the
  covariance only if the two noises are uncorrelated, but its variance grows. Pre-averaging or subsampling helps.
- *Lead-lag?* Shift one series' times by \(\ell\) and recompute; the \(\ell\) that maximises HY estimates the lag.
- *Why does the previous-tick estimate shrink on fine grids?* See "The Epps Effect" for the exact expectation.
