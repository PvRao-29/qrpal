### The idea
Sorting into buckets turns a signal into portfolios without assuming a linear relationship. The top-minus-bottom
spread is a dollar-neutral portfolio whose average return estimates how much the signal is worth, and the time
series of spreads gives its uncertainty, just as in Fama-MacBeth.

### Derivation
- Buckets: with distinct values, \(r = 1..n\) and \(\lfloor q(r-1)/n\rfloor\) puts \(\lfloor n/q\rfloor\) or \(\lceil n/q\rceil\) names in each
  bucket. With ties the shared average rank keeps them together, so buckets can be uneven or empty.
- Exactness: twice an average rank is an integer, so the floor can be computed as \(q(2r - 2) \mathbin{//} 2n\) with no
  floating point.
- Spread: \(\bar r_{top,t} - \bar r_{bottom,t}\); summary \(t = \bar s\sqrt T/\mathrm{sd}(s)\).
- Example period 2: ranks 1-7 give buckets 0, 0, 0, 1, 1, 2, 2; bottom mean 0, top mean 0.035.

### Sanity checks
- A signal unrelated to returns has spreads centred on zero with t-statistics roughly standard normal.
- All values tied: they share the middle rank \((n+1)/2\), so they all land in the one bucket \(\lfloor q(n-1)/2n\rfloor\) and there is no spread.
- Fewer names than buckets: the top bucket can be empty; with \(n = q\) each bucket has one name and the spread is
  one stock minus another, very noisy.

### Usual mistakes
- Breaking ties by order, so that a coarse score's "top" bucket depends on the index.
- Bucketing on the signal universe, then dropping names with missing returns (the buckets are then unequal and
  biased toward names that survive).
- Using the period's own returns to form the signal (look-ahead), or comparing deciles of different universes.
- Ignoring the middle: a strong spread with a non-monotone pattern across buckets is fragile.

### Follow-ups an interviewer asks next
- *Value-weighted or equal-weighted?* Equal weights overweight small stocks, where the signal may be strongest and
  costs highest.
- *Is the spread neutral?* Dollar-neutral, not beta- or sector-neutral: neutralise the signal first (see
  "Neutralising Against Factors").
- *How many periods do you need?* For a spread with monthly Sharpe 0.2, a t of 2 needs about 100 months; and with
  many signals tried, the bar is higher (multiple testing).
