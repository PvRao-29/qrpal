### The idea
Both schemes are index bookkeeping, and the only hard part is being exact about which observations share
information. Walk-forward avoids the question by training only on the past. K-fold trains on both sides of the
test block, so you have to cut out everything whose label touches a test label, plus a little more afterwards.

### Derivation
**Walk-forward.** Test block \(j = 0, 1, \dots\) is \([\,\text{train} + j\cdot\text{test},\ \text{train} + (j+1)\cdot\text{test}\,)\)
and exists while its end is at most \(n\), so there are \(\lfloor (n - \text{train}) / \text{test} \rfloor\) splits
(none if that is negative). The training window ends at the test start \(s\) and begins at \(s - \text{train}\)
(rolling) or 0 (anchored).

**Purged k-fold.** Write \(h\) for the horizon and \([a, b)\) for the test block. Label windows are the closed
intervals \([i, i+h]\), so observations \(i\) and \(j\) overlap exactly when \(|i - j| \le h\). The test windows
together cover \([a,\ b-1+h]\). A training observation overlaps that when \(i \le b-1+h\) and \(i + h \ge a\):

$$\text{left purge } [a-h,\ a), \qquad \text{right purge } [b,\ b+h), \qquad \text{embargo } [b+h,\ b+h+e).$$

The training set is \(\{i < a - h\} \cup \{i \ge b + h + e\}\), clipped to \(0..n-1\).

### Sanity checks
- \(h = 0\), \(e = 0\) gives ordinary k-fold. An interior fold loses \(2h + e\) training observations, the first
  fold \(h + e\), the last fold \(h\).
- If \(h\) is comparable to the fold size, purging eats the training set: k-fold needs \(n/k \gg h\).
- With \(n = 10\), train 4, test 2 there are \((10-4)/2 = 3\) walk-forward splits.

### Usual mistakes
- Purging only after the test block. A training label just *before* the block looks forward into it.
- Treating the embargo as symmetric. It exists because features built after the test block are serially
  correlated with the block; training data from before it could not have seen it.
- Off-by-one on the horizon: with closed windows, \(h\) observations go on each side, not \(h - 1\) or \(h + 1\).
- Letting a partial last test block through, or stepping the walk-forward by 1 instead of by `test`.

### Follow-ups an interviewer asks next
- Why does k-fold fail on financial data at all? (Observations are not i.i.d.: overlapping labels and
  autocorrelated features put near-copies of test points in the training set.)
- What does walk-forward give up? (It tests one historical path, the early splits train on little data, and the
  first `train` observations are never tested.)
- Rolling or anchored? (Anchored uses more data and has lower variance; rolling adapts if the relationship drifts.)
- How do you get more than one path out of k folds? (Combinatorial purged CV: test on every choice of several
  folds and stitch the pieces into multiple backtest paths.)
