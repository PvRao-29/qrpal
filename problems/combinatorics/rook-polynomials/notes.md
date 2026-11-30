### The idea
Count the permutations that use **no** forbidden cell by inclusion-exclusion over the forbidden cells they do use.
A set of forbidden cells can all be used by one permutation only if no two share a row or a column, which is exactly
a placement of non-attacking rooks; and once \(k\) such cells are fixed, the other \(n - k\) rows can be completed in
\((n-k)!\) ways. So the whole problem reduces to the rook numbers of the (small) forbidden board.

### Derivation
For a forbidden cell \(c\), let \(A_c\) be the permutations using it. Inclusion-exclusion:

$$\#\Big(\bigcap_c \overline{A_c}\Big) = \sum_{S}(-1)^{|S|}\Big|\bigcap_{c \in S}A_c\Big| = \sum_{k}(-1)^k r_k\,(n-k)!,$$

since \(\bigcap_{c\in S}A_c\) is empty unless \(S\) is non-attacking, and then has \((n - |S|)!\) elements.

**Rook numbers by DP.** Process the rows of the board; the state is the set of board columns already holding a rook.
Each row places no rook, or one on a free cell of its own. The rook polynomial factorises over blocks of the board
that share no row or column, and obeys \(R_B(x) = R_{B - c}(x) + x\,R_{B / c}(x)\) (cell \(c\) unused, or used, deleting its row
and column).

**Ménage.** The forbidden cells \((i, i)\) and \((i, i+1)\) form, as edges between rows and columns, a single cycle of
length \(2n\). Non-attacking rooks are sets of pairwise non-adjacent edges of the cycle: \(r_k = \frac{2n}{2n-k}\binom{2n-k}{k}\). Then

$$U_n = \sum_{k=0}^n (-1)^k\frac{2n}{2n-k}\binom{2n-k}{k}(n-k)!.$$

### Sanity checks
- The diagonal board gives \(r_k = \binom nk\) and the derangement numbers \(n!\sum_k (-1)^k/k!\).
- Ménage numbers 0, 0, 1, 2, 13, 80, 579, 4738; \(U_n/n! \to e^{-2}\) (two forbidden seats each, roughly independent).
- A full row of forbidden cells gives 0: the rook numbers then make the alternating sum vanish exactly.

### Usual mistakes
- Subtracting \(|\text{cells}|\cdot(n-1)!\) and stopping: the overlaps are where the work is.
- Counting sets of forbidden cells that share a row: those cannot be used by one permutation.
- Mishandling \(n = 1, 2\) for the ménage formula, where the two forbidden cells of a row coincide or the cycle
  degenerates.

### Follow-ups an interviewer asks next
- *Probability a random seating has no couple adjacent, for large \(n\)?* About \(e^{-2} \approx 0.135\).
- *Why is the rook polynomial of a disconnected board the product of its parts?* Placements on the parts are chosen
  independently; the degrees add.
- *Permanent of a 0/1 matrix?* Exactly the number of permutations avoiding the zero cells: in general #P-hard, which is
  why the small-board structure matters.
