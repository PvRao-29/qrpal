### The idea
Intervals in arbitrary order interact in complicated ways; sorted by start they interact only with their
neighbours. Sorting costs \(O(n \log n)\) and turns both questions into a single left-to-right sweep. "Sort, then
sweep" is the standard reduction for anything about overlaps.

### Derivation
**Merge.** Sort by start. Keep the block being built, \([s, e]\). For the next interval \([a, b]\) (so \(a \ge s\)):

- if \(a \le e\), it overlaps or touches the block: set \(e = \max(e, b)\);
- otherwise nothing later can reach back either (later starts are even larger), so close the block and start a
  new one at \([a, b]\).

**Peak concurrency (sweep line).** Each interval contributes two events: \(+1\) at its start and \(-1\) at its end.
Sort the \(2n\) events by time and run a counter through them; the answer is the largest value the counter
reaches. Because the intervals are closed, an interval ending at \(t\) and one starting at \(t\) are both open at
\(t\), so **at equal times the starts must be processed before the ends**. Encoding events as `(time, 0)` for a
start and `(time, 1)` for an end makes an ordinary sort do that.

Both are \(O(n \log n)\) for the sort plus an \(O(n)\) sweep.

### Sanity checks
- Nested intervals \([1,10], [2,9], [3,8], [4,7]\): one merged block, concurrency 4.
- A relay \([1,2], [2,3], [3,4]\): one merged block, concurrency 2 (never 3: the first and third do not meet).
- The maximum is always attained at some interval's start, so only start times need to be checked.
- Average concurrency is (total holding time) / (time span). A strategy holding 15 minutes, trading 500 times in
  a 390-minute day, has about \(500 \times 15 / 390 \approx 19\) positions on at a typical moment.

### Usual mistakes
- Not sorting, and comparing each new interval with all blocks so far: \(O(n^2)\).
- Extending the block with `e = b` instead of `max(e, b)`: a nested interval then *shrinks* the block.
- Processing ends before starts at equal times, which reports 1 for `[1, 4], [4, 6]`. (For half-open intervals
  \([s, e)\) that order would be the correct one. Decide which convention your data uses.)
- Using `<` where the convention needs `<=`, so that touching intervals fail to merge.
- Counting, for each interval, how many others overlap it. That is a different number (its degree), not the
  number simultaneously open.

### Follow-ups an interviewer asks next
- *Why does concurrency matter statistically?* Overlapping positions share market moves, so their PnLs are
  correlated; the effective number of independent bets is far below the trade count, and a Sharpe ratio or
  t-statistic computed per trade is overstated.
- *Total time in the market?* Sum \(e - s\) over the merged blocks.
- *Concurrency as a function of time?* The same sweep, recording the counter at every event: a step function.
- *Intervals arrive online and you must answer "is time \(t\) covered" at any moment?* Keep the merged blocks in a
  sorted structure and binary-search; inserting a new interval merges with its neighbours.
