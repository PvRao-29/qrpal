### The idea
A strictly dominated strategy is never a best response, so a rational player never uses it. Once it is gone the
opponent faces a smaller game in which more of *their* strategies may be dominated, and so on. Each step only uses
"the opponent is rational, and knows that I am, and ...", one level deeper each round.

### Derivation
Keep the live sets \(R\) and \(C\). Remove row \(i\) if some row \(k\) has \(A_{kj} > A_{ij}\) for all \(j \in C\);
remove column \(j\) if some column \(l\) has \(B_{il} > B_{ij}\) for all \(i \in R\). Repeat until nothing changes.

**Order does not matter.** If \(k\) dominates \(i\) against a set of columns, it still dominates \(i\) against any
subset of them. So removing other strategies never rescues a dominated one: every strategy that is removable at
some point stays removable until it is removed, and every elimination order ends at the same set (the largest
product set in which nothing is dominated). With **weak** dominance this fails: a weak dominance can disappear
when a column is removed, and different orders can end in different games.

**Mixtures.** Row \(i\) is dominated by \(q\,k + (1-q)\,l\) iff some \(q \in [0,1]\) has
\(q(A_{kj} - A_{lj}) > A_{ij} - A_{lj}\) for every live \(j\). Each inequality is a strict bound on \(q\) from one
side, so the feasible set is an interval; it is non-empty iff the largest lower bound is below the smallest upper
bound. In general (more strategies) the test is a small linear program: maximise \(\varepsilon\) subject to
\(\sum_k \sigma_k A_{kj} \ge A_{ij} + \varepsilon\), \(\sigma\) a probability vector.

### Sanity checks
- Prisoner's dilemma: defect dominates for both, one round each.
- Matching pennies and rock-paper-scissors: nothing is dominated even by mixtures; dominance alone says nothing.
- \(A = [[4, 0], [0, 4], [2, 2]]\): the half-half mixture pays exactly 2, so row 2 survives. Strict means strict.

### Usual mistakes
- Comparing against all of the opponent's strategies instead of the remaining ones (one round only).
- Treating "never strictly worse" (weak dominance) as dominance.
- Testing only pure dominators and missing \([1, 1]\) below the mixture of \([3, 0]\) and \([0, 3]\).
- Breaking out after the first removal without iterating to a fixed point.

### Follow-ups an interviewer asks next
- *Never a best response vs dominated?* In a two-player game a strategy is strictly dominated by a mixed strategy
  iff it is a best response to no belief about the opponent (a separating-hyperplane, or LP duality, argument).
- *Does the survivor set contain every Nash equilibrium?* Yes: no equilibrium puts weight on a strictly dominated
  strategy. If one profile survives, it is the unique equilibrium.
- *What about the 2/3-of-the-average game?* Iterated dominance drives every guess to 0, one level of reasoning per
  round; real players stop after one or two levels.
