### The idea
The state is (my banked score, your banked score, my turn total), and the value is my probability of winning. It
satisfies a Bellman equation with a max over roll and hold. Unlike a one-player stopping problem, it is circular:
busting gives the opponent the same two banked scores, and their winning chance there feeds back into mine. Order
the computation so that only that two-state cycle remains, and solve the cycle exactly.

### Derivation
With \(s\) faces and target \(T\):

$$P(i, j, k) = \max\Big(\underbrace{\tfrac1s\big[1 - P(j, i, 0)\big] + \tfrac1s\sum_{r=2}^{s} P(i, j, k + r)}_{\text{roll}},\ \underbrace{1 - P(j, i + k, 0)}_{\text{hold},\ k \ge 1}\Big),$$

with \(P(i, j, k) = 1\) once \(i + k \ge T\).

**Order.** Holding moves to a pair of banked scores with a larger sum; rolling stays in the same pair (larger \(k\)) or
busts to \((j, i, 0)\), the same pair. So handle the pairs \(\{(i, j), (j, i)\}\) by decreasing \(i + j\). Inside a pair,
for a given \(y = P(j, i, 0)\) the turn values follow by backward recursion on \(k\), and \(x = P(i, j, 0)\) is a
piecewise-linear, non-increasing function \(f(y)\); likewise \(y = g(x)\).

**The cycle.** Fix the roll/hold choices; then \(x = a + by\) and \(y = a' + b'x\), so
\(x = \frac{a + ba'}{1 - bb'}\). Recompute the best choices at the new point and repeat (policy iteration): a few rounds
per pair. Plain value iteration also works, since \(|b|, |b'| < 1\) (a turn can end without a bust), but it converges
slowly where busting is likely, and its stopping rule needs care: a change below \(\varepsilon\) bounds the error only
by \(\varepsilon\rho/(1 - \rho)\) for contraction factor \(\rho\).

Cost \(O(T^3 s)\): \(T^2\) pairs, up to \(T\) turn totals, \(s\) faces.

### Sanity checks
- \(T = 1\) (or 2 with a six-sided die): \(\frac{s}{s+1}\) from \(p = \frac{s-1}{s} + \frac1s(1 - p)\).
- The standard game (100 points, six-sided die): the first player wins about 53.06%.
- Far behind near the end, the optimal player keeps rolling well past 20; far ahead, it holds early.

### Usual mistakes
- Treating the opponent's response as fixed (one-player optimisation) instead of solving both sides together.
- Stopping value iteration when successive values differ by \(10^{-9}\) and reporting nine correct digits.
- Allowing a hold at turn total 0 (an infinite loop of passing) or forgetting that reaching the target mid-turn
  wins immediately.

### Follow-ups an interviewer asks next
- *How good is "hold at 20"?* It maximises the expected points of one turn, not the chance of winning the race: it
  ignores both scores.
- *How much is moving first worth?* About 3 points of win probability over 50% in the standard game.
- *Scale it up?* Policy iteration on each pair, vectorised over the turn totals, solves the standard game in well
  under a second in compiled code; the same layering idea applies to any race game with a "reset" move.
