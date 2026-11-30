### The idea
Burnside's lemma: the number of distinct colourings is the average, over the symmetry group, of the number of
colourings each symmetry fixes. A symmetry fixes a colouring exactly when every cycle it makes on the faces (or
cells) is one colour, so it fixes \(k^{\#\text{cycles}}\) colourings. All the work is listing the group by cycle type.

### Derivation
**The cube's 24 rotations** (axes through face centres, vertices, edge midpoints):

| rotation | how many | cycles on faces |
|---|---|---|
| identity | 1 | 6 |
| \(\pm 90°\) about a face axis | 6 | 3 (the two faces on the axis, and a 4-cycle) |
| \(180°\) about a face axis | 3 | 4 |
| \(\pm 120°\) about a vertex axis | 8 | 2 (two 3-cycles) |
| \(180°\) about an edge axis | 6 | 3 (three 2-cycles) |

$$\frac{k^6 + 3k^4 + 12k^3 + 8k^2}{24}.$$

**The board.** A quarter turn makes 4-cycles of cells (plus the fixed centre when \(n\) is odd): \(\lceil n^2/4\rceil\) cycles; a
half turn makes 2-cycles: \(\lceil n^2/2 \rceil\). A midline reflection fixes a middle row or column only when \(n\) is odd:
\(n\lceil n/2\rceil\) cycles; a diagonal reflection fixes the \(n\) diagonal cells: \(n(n+1)/2\). Average over 4 or 8 elements.

**Fixed counts (Pólya).** Replace \(k^{\#\text{cycles}}\) by the number of ways to colour the cycles with the required totals:
the coefficient of \(x_1^{c_1}\cdots x_m^{c_m}\) in \(\prod_{\text{cycles}}(x_1^{L} + \dots + x_m^{L})\). For counts \((3, 3)\): the identity
fixes \(\binom63 = 20\); a face half-turn (cycles 1, 1, 2, 2) fixes 4 (one fixed face and one 2-cycle make a 3); a vertex
turn (3, 3) fixes 2; face quarter-turns and edge turns fix none. \((20 + 3\cdot4 + 8\cdot2)/24 = 48/24 = 2\).

### Sanity checks
- \(k = 1\): 1. \(k = 2\): 10 (by number of black faces 0..6: 1, 1, 2, 2, 2, 1, 1).
- Six different colours: \(720/24 = 30\), since no non-trivial rotation can fix a colouring with all faces distinct.
- The answers are always integers; a non-integer means a wrong cycle count.
- For large \(k\) the count is about \(k^6/24\): almost every colouring has 24 distinct images.

### Usual mistakes
- Counting 48 symmetries (including reflections) for a physical cube.
- Forgetting the centre cell (odd \(n\)) in the board's rotation cycles, or treating every reflection of the square
  alike: midlines and diagonals have different cycle counts when \(n\) is even.
- Dividing \(k^6\) by 24.

### Follow-ups an interviewer asks next
- *Colour the 8 vertices instead?* Same group, different cycle types (identity 8, face quarter-turns two 4-cycles,
  face half-turns four 2-cycles, vertex turns 1+1+3+3, edge turns four 2-cycles): \((k^8 + 17k^4 + 6k^2)/24\).
- *Number of distinct dice (faces 1..6 each once)?* 30; with opposite faces summing to 7, 2.
- *Why is the cube's rotation group isomorphic to \(S_4\)?* It permutes the four long diagonals, faithfully.
