### The idea
Write ballot number \(t\) into the row of the candidate it is for. The running counts are the row lengths filled so
far, so "counts stay weakly ordered" says that the filled part is always a valid shape: the filling increases
along rows (ballots are written left to right in order) and down columns (a cell is filled only after the cell
above it). Good orders are exactly the standard Young tableaux of the final shape, and the hook length formula
counts those.

### Derivation
**Hook length formula.** For cell \(c\), its hook is \(c\) itself, the cells to its right and the cells below it:
\(h(c) = (\lambda_i - j) + (\lambda'_j - i) + 1\) with \(\lambda'\) the column lengths (1-indexed \(i, j\)). Then

$$f^\lambda = \frac{n!}{\prod_c h(c)}.$$

One heuristic proof: a random filling is a tableau iff every cell holds the smallest number in its hook, "probability
\(1/h(c)\)", and these events behave as if independent (the real proof uses the branching rule, which the formula
satisfies).

**Ballots.** \(P = f^\lambda \big/ \binom{n}{a_1, \dots, a_m}\). Two candidates: shape \((a, b)\) gives \(f = \binom{a+b}{b} - \binom{a+b}{b-1}\) and
\(P = (a - b + 1)/(a + 1)\), the weak ballot answer.

**All shapes.** Robinson–Schensted maps permutations bijectively to pairs \((P, Q)\) of tableaux of the same shape, so
\(\sum_\lambda (f^\lambda)^2 = n!\), and inverting the permutation swaps \(P\) and \(Q\). Involutions are therefore the permutations
with \(P = Q\): \(\sum_\lambda f^\lambda = t_n\), with \(t_n = t_{n-1} + (n-1)t_{n-2}\).

### Sanity checks
- Two equal rows \((k, k)\): the Catalan number \(C_k\). One row or one column: 1.
- \(f^{(2,1)} = 2\): hooks 3, 1, 1, and \(3!/3 = 2\).
- Involutions: 1, 1, 2, 4, 10, 26, 76, 232.

### Usual mistakes
- Hooks that count the cells to the left or above: the hook goes right and down only.
- Using strict ordering (\(c_1 > c_2\)) when the question allows ties; the strict version is a different count (shifted
  shapes), and is 0 at the first ballot for more than one candidate anyway.
- Enumerating all partitions of \(n\) for the follow-up: there are \(p(2000) \approx 10^{45}\) of them.

### Follow-ups an interviewer asks next
- *Number of permutations of \(n\) whose longest increasing subsequence has length at most \(k\)?* \(\sum_{\lambda_1 \le k}(f^\lambda)^2\), since
  RSK sends the longest increasing subsequence to the first row length.
- *Probability that, counting three candidates with \(a, a, a\) votes, nobody ever trails the next?* \(f^{(a,a,a)}/\binom{3a}{a,a,a}\), which
  decays like \(a^{-3}\).
- *Strictly-ahead ballots for two candidates?* \((a - b)/(a + b)\), by reflection or the cycle lemma.
