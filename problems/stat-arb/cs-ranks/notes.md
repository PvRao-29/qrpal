### The idea
Ranks are the most robust transform of a score: an outlier can move one weight by at most one rank step, and any
increasing transform of the scores gives the same portfolio. Centring makes the book dollar-neutral, and scaling
by the absolute sum fixes its gross size. Demeaning within groups is the same idea one level down: it removes the
part of the signal that is common to an industry.

### Derivation
- Sorted positions \(i..j\) (1-based) hold a run of equal values; each gets \((i + j)/2\). The ranks always sum to
  \(n(n+1)/2\), so centring on \((n+1)/2\) gives weights that sum to zero, ties included.
- Gross: \(\sum|c_i|\) is about \(n^2/4\) for distinct ranks, so each weight is of order \(1/n\).
- Group demeaning: \(v_i - \bar v_{g(i)}\). Within every group the results sum to zero, so the book has no net
  position in any industry (equal-weighted).

### Sanity checks
- `[1, 2, 3, 1000]` and `[1, 2, 3, 4]` give the same weights, \(\pm 0.375, \pm 0.125\).
- Two names: \(\pm 0.5\).
- All tied: no information, no portfolio.

### Usual mistakes
- Breaking ties by position (the first of two equal scores ranked lower): a coarse score then has an arbitrary
  bias by index.
- Ranking the missing values (as 0, or last) instead of leaving them out.
- Ranking first and demeaning by group afterwards and calling it industry-neutral ranks: the ranks are then
  global. Rank within each industry if that is what you mean.

### Follow-ups an interviewer asks next
- *Ranks or z-scores?* Ranks throw away the size of extreme scores; z-scores keep it but need winsorising. Many
  shops rank and then map to normal quantiles.
- *Is a rank-weighted book beta-neutral?* No, only dollar-neutral; neutralise to beta and other factors by
  regression (see "Neutralising Against Factors").
- *How do you evaluate it?* By its rank IC or by quantile spreads (see "Top Minus Bottom").
