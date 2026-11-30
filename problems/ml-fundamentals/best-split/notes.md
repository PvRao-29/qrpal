### The idea
The squared error of a group about its own mean depends on the group only through three totals: the count, the
sum and the sum of squares. Sort the rows by the feature once, and moving the threshold one step to the right
moves one row from the right group to the left. All three totals update in \(O(1)\), so every candidate can be
scored in a single sweep.

### Derivation
For a group of \(n\) values with sum \(S\): \(\sum_i (y_i - \bar y)^2 = \sum_i y_i^2 - S^2/n\). For a split,

$$\mathrm{SSE} = \sum_i y_i^2 - \Big(\frac{S_L^2}{n_L} + \frac{S_R^2}{n_R}\Big).$$

The first term is the same for every threshold, so the best split **maximises**
\(S_L^2/n_L + S_R^2/n_R\), with \(S_L\) a running sum over the sorted rows and \(S_R = S - S_L\). Subtracting from
the cost before the split, \(\sum_i y_i^2 - S^2/n\), gives the gain in a form worth remembering:

$$\text{gain} = \frac{S_L^2}{n_L} + \frac{S_R^2}{n_R} - \frac{S^2}{n} = \frac{n_L\, n_R}{n}\,\big(\bar y_L - \bar y_R\big)^2 \;\ge\; 0 .$$

A split is good when the two side means are far apart **and** both sides are large.

Details that decide correctness: only positions where the next sorted \(x\) is different are candidates; the
threshold is the midpoint of those two values; and a strict "better than" comparison while sweeping upwards
keeps the smallest threshold on ties.

### Sanity checks
- A perfect step leaves SSE 0, and the gain equals the whole of \(\sum (y_i - \bar y)^2\).
- Constant \(y\): every candidate has gain 0. Constant \(x\): no candidate.
- Two rows: the only split isolates each row, SSE 0.
- Pure noise with variance \(\sigma^2\): a split fixed in advance has expected gain \(\sigma^2\). The **best** of the
  \(n - 1\) candidates averages about \(4.3\,\sigma^2\) at \(n = 50\) and \(5.5\,\sigma^2\) at \(n = 500\). Searching
  manufactures gain.

### Usual mistakes
- Recomputing both sides from scratch for each candidate: \(O(n^2)\).
- Splitting between two rows with the same \(x\), which no threshold can do.
- Minimising the sum of the two side *variances*. That ignores the side sizes and loves tiny leaves.
- Using \(\sum y^2 - S^2/n\) when \(y\) has a large mean. The two terms nearly cancel; subtract the mean of \(y\)
  first, or recompute the winning split directly.

### Follow-ups an interviewer asks next
- How does a tree use this? (At each node, take the best split over all features, recurse on both sides, and stop
  at a depth, leaf-size or minimum-gain limit. Greedy, with no look-ahead.)
- What changes for classification? (Replace squared error by Gini impurity or entropy. The same running counts
  give \(O(1)\) updates.)
- Does rescaling or taking the log of \(x\) change the tree? (No. Only the order of \(x\) matters, so trees are
  invariant to monotone transformations of a feature.)
- Why are single trees unstable? (A small change in the data can flip the first split, and everything below it
  changes. Averaging many trees, or boosting many small ones, is the cure.)
