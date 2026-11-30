### The idea
Sort the observations by \(x\). Now \(x\) is increasing along the list, so a pair is discordant exactly when its
two \(y\) values appear in the wrong order: \(D\) is the number of **inversions** of the \(y\) sequence. Counting
inversions is the textbook job of merge sort, which sorts and counts in the same \(O(n \log n)\) pass. And without
ties \(C = \binom n2 - D\), so one count is enough.

### Derivation
**Counting inversions by divide and conquer.** Split the sequence in half. An inversion lies entirely in the left
half, entirely in the right half, or straddles the two. Count the first two kinds recursively, which also returns
each half sorted. For the third kind, merge the sorted halves: whenever the next element comes from the **right**
half, it is smaller than every element still waiting in the left half, and each of those is one inversion. Add
"number remaining on the left" at that moment. The merge is linear, so \(T(n) = 2T(n/2) + O(n) = O(n \log n)\).

**No ties.**
$$\tau = \frac{C - D}{n_0} = \frac{n_0 - 2D}{n_0} = 1 - \frac{4D}{n(n-1)} .$$

**Ties (Knight's algorithm).** Classify all \(n_0\) pairs: concordant, discordant, tied in \(x\) only, tied in \(y\)
only, tied in both (\(n_3\) of those). The tied pairs number \(n_1 + n_2 - n_3\) by inclusion-exclusion, so

$$C + D = n_0 - n_1 - n_2 + n_3 .$$

Each \(n_\bullet\) comes from run lengths in sorted data: a group of \(t\) equal values contributes \(t(t-1)/2\)
pairs. Sort by \(x\) for \(n_1\), by \(y\) for \(n_2\), and by the pair \((x, y)\) for \(n_3\).

For \(D\), sort the observations by \((x, y)\), that is by \(x\) with ties broken by \(y\), and count **strict**
inversions of the \(y\) sequence (merge the right element first only when it is strictly smaller). Then

- pairs tied in \(x\) sit in ascending \(y\) order, so they produce no inversion;
- pairs tied in \(y\) are not strict inversions, so they are not counted;
- what is left is exactly \(x_i < x_j\) with \(y_i > y_j\): the discordant pairs.

Finally \(C - D = (n_0 - n_1 - n_2 + n_3) - 2D\), divided by \(\sqrt{(n_0 - n_1)(n_0 - n_2)}\).

### Sanity checks
- Identical order: \(D = 0\), \(\tau = 1\). Reversed: \(D = n_0\), \(\tau = -1\). Independent: \(D \approx n_0/2\), \(\tau \approx 0\).
- \(\tau\) has a direct reading: (probability a random pair is concordant) minus (probability it is discordant).
  \(\tau = 0.4\) means 70% of pairs agree.
- Any increasing transformation of \(x\) or of \(y\) (log, cube, rank) leaves \(\tau\) unchanged.
- For bivariate normal data \(\tau = \tfrac{2}{\pi}\arcsin\rho\): a Pearson correlation of 0.5 is \(\tau = 1/3\).

### Usual mistakes
- Sorting by \(x\) alone when there are ties: equal-\(x\) observations arrive in arbitrary \(y\) order and their
  inversions are counted as discordant.
- Counting non-strict inversions (`<=` in the merge), which counts \(y\)-ties as discordant.
- Dividing by \(n_0\) with ties (that is tau-a, which cannot reach \(\pm 1\) when there are ties).
- Subtracting \(n_1 + n_2\) without adding back \(n_3\).
- Computing Spearman instead: related, but a different number (0.6 on the first example, not 0.4).
- Inserting into a sorted list with `bisect` to count: \(O(n^2)\) element moves. In CPython the moves are a fast
  `memmove`, so it survives \(n = 10^5\) and even beats a pure-Python merge sort below \(n \approx 30{,}000\). But
  its time quadruples each time \(n\) doubles, and at a million observations it is hopeless.

### Follow-ups an interviewer asks next
- *Kendall or Spearman for a signal?* Spearman is Pearson on ranks: cheap (\(O(n \log n)\) from one sort) and the
  usual "rank IC". Kendall has the pair-probability reading, a cleaner null distribution and is a little more
  robust; for the same data \(|\rho_S|\) is typically about \(1.5\,|\tau|\) when both are small.
- *Standard error of \(\tau\) under independence?* \(\operatorname{Var}(\tau) = \dfrac{2(2n+5)}{9n(n-1)}\), about
  \(4/(9n)\).
- *Another \(O(n \log n)\) method?* Replace \(y\) by ranks and sweep with a Fenwick tree, counting earlier elements
  that are larger.
- *Why rank correlations for signals at all?* Returns are heavy-tailed; one earnings gap can create or destroy a
  Pearson IC. Ranks bound every observation's influence.
