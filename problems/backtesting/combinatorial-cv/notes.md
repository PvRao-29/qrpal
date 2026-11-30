### The idea
K-fold tests every observation once, so it yields one out-of-sample history. Holding out \(k\) groups at a time
tests every group several times, each time with a model trained on different data, and those repeated
predictions can be dealt out into several complete histories. The counting is a double count of
(split, test group) pairs, and the splits themselves are interval bookkeeping.

### Derivation
**Splits.** Choosing \(k\) of \(g\) groups: \(\binom{g}{k}\).

**Paths.** Fix one group. It is in the test set of a split exactly when the other \(k - 1\) test groups are chosen
from the remaining \(g - 1\), so it is tested \(\binom{g-1}{k-1}\) times, the same for every group. A path needs
one prediction for each of the \(g\) groups and no prediction is used twice, so the number of paths is the number
of predictions per group:

$$\varphi = \binom{g-1}{k-1} = \frac{k}{g}\binom{g}{k}.$$

The second form is the double count: \(\binom{g}{k}\) splits times \(k\) test groups each, shared out over \(g\)
groups per path. To build the paths, list for each group the splits that test it, in order; path \(j\) takes the
\(j\)-th entry of every list.

**Ranges.** Group \(i\) covers \([a_i, a_{i+1})\) with sizes \(\lfloor n/g \rfloor + 1\) for the first \(n \bmod g\)
groups. For a combination, walk the groups in order and extend the current range whenever the next chosen group
starts where the last one ended. The training ranges are the same walk over the groups not chosen.

**Purging.** Observations \(i\) and \(j\) overlap when \(|i - j| \le h\). Around a test range \([a, b)\) that removes
\([a - h, a)\) and \([b, b + h)\). Seen from a training range \([c, d)\): move \(c\) up by \(h\) if a test range ends at
\(c\) (that is, \(c > 0\)), move \(d\) down by \(h\) if one starts at \(d\) (\(d < n\)), and drop the range if \(c \ge d\).
The ends of the data are not boundaries with a test block, so nothing is removed there.

### Sanity checks
- \(k = 1\) is ordinary k-fold: \(g\) splits and one path, and `cpcv_purged` reproduces this topic's purged k-fold
  with no embargo.
- \(g = 6, k = 2\): 15 splits, each group tested 5 times, 5 paths, every model trained on 4/6 of the data.
  \(g = 10, k = 2\): 45 splits and 9 paths on 80% of the data.
- A split has at most \(2k\) boundaries between test and training data, so purging costs at most \(2kh\)
  observations. A training block of one group between two test blocks vanishes once \(2h\) reaches the group
  size: keep \(n/g \gg h\).
- More held-out groups means more paths but less training data per model, \((g - k)/g\) of it.

### Usual mistakes
- Answering \(\binom{g}{k}\) for the number of paths, or dividing by \(g\) and forgetting the factor \(k\).
- Leaving adjacent test groups as separate ranges, then purging "between" them where there is no training data.
- Purging only after a test block, or shrinking a training range at index 0 or \(n\) where it touches nothing.
- Giving the extra observations to the last groups, or listing the combinations in another order.
- Reporting ranges that purging has emptied.

### Follow-ups an interviewer asks next
- What do you do with several paths? (Compute the Sharpe ratio of each and look at the distribution: its
  spread and its lower tail, not only the mean. One walk-forward path gives a single draw.)
- Are the paths independent? (No. They are built from the same data and their models share most of their
  training sets, so the spread across paths understates the true uncertainty.)
- What does CPCV give up compared with walk-forward? (The historical interpretation: models are trained on
  data from after the period they are tested on. It measures a model's generalisation, not a tradable history.)
- Where would an embargo go? (After each test range, on top of the purge: drop a further few training
  observations there because features built after the test block are serially correlated with it.)
