### The idea
Without caps, Lagrange says: at the optimum every coordinate has the same marginal value \(\lambda\), otherwise
you would move capital from a low one to a high one. With caps, a coordinate has two ways to be optimal. Either
it is **free** and its marginal value equals \(\lambda\), or it is **stuck at its cap** with a marginal value
still above \(\lambda\): it would like more and is not allowed. That is all the KKT conditions say here, and it
reduces an \(n\)-dimensional problem to finding one number.

### Derivation
The marginal value of coordinate \(i\) is \(\dfrac{a_i}{2\sqrt{x_i}}\), which falls as \(x_i\) grows. Attach a
multiplier \(\lambda\) to the budget and \(\mu_i \ge 0\) to each cap. Stationarity and complementary slackness:

$$\frac{a_i}{2\sqrt{x_i}} = \lambda + \mu_i, \qquad \mu_i\,(\text{cap}_i - x_i) = 0 .$$

- Free (\(x_i < \text{cap}_i\)): \(\mu_i = 0\), so \(x_i = \dfrac{a_i^2}{4\lambda^2} = c\,a_i^2\) with the common
  **level** \(c = \dfrac{1}{4\lambda^2}\).
- Capped (\(x_i = \text{cap}_i\)): \(\mu_i = \dfrac{a_i}{2\sqrt{\text{cap}_i}} - \lambda \ge 0\), which says
  \(\text{cap}_i \le c\,a_i^2\).
- The lower bound never binds: the first unit of capital has infinite marginal value.

Both cases in one line:

$$x_i = \min(\text{cap}_i,\; c\,a_i^2), \qquad \text{with } c \text{ chosen so that } \sum_i \min(\text{cap}_i, c\,a_i^2) = B .$$

The left side is continuous and increasing in \(c\), rising from 0 to \(\sum_i \text{cap}_i\), so \(c\) exists
and (below full capacity) is unique. The objective is strictly concave, so this KKT point is the optimum.

**Finding \(c\) (water-filling).** Coordinate \(i\) fills up when the level reaches \(r_i = \text{cap}_i / a_i^2\).
Sort by \(r_i\). If the first \(k\) coordinates are capped, the level is

$$c_k = \frac{B - \sum_{\text{capped}} \text{cap}_i}{\sum_{\text{free}} a_j^2}.$$

Walk up from \(k = 0\): if the next coordinate has \(r \le c_k\), cap it and recompute; otherwise stop. Capping a
coordinate that wanted more than its cap releases budget, so \(c_k\) never decreases. That is why earlier
decisions stay valid and why everything after the first free coordinate is free too. Cost: one sort.
(Bisection on \(c\) is an equally correct, slightly slower alternative: the sum is monotone in \(c\).)

**The multiplier.** \(\lambda = \dfrac{1}{2\sqrt c}\) is the common marginal value of the free coordinates, and by
the envelope theorem it is \(dV/dB\): an extra unit of budget can only go to coordinates that have room, and they
all value it at \(\lambda\). Capped coordinates value it more, but cannot take it.

### Sanity checks
- No caps: \(x_i = B\,a_i^2 / \sum_j a_j^2\), \(V = \sqrt{B \sum_j a_j^2}\), \(\lambda = \tfrac12\sqrt{\sum_j a_j^2 / B}\).
  For \(a = (3,2,1)\), \(B = 7\): \(x = (4.5, 2, 0.5)\) and \(\lambda = 0.707\).
- \(a = (3,2,1)\), caps \((1,3,10)\), \(B = 9\): \(x = (1, 3, 5)\). Marginal values 1.5, 0.577, 0.224. The free
  coordinate sets \(\lambda = 0.224\); both capped ones sit above it.
- At the optimum no small transfer between two coordinates helps. Checking this for every pair is a complete
  test of an answer.

### Usual mistakes
- **Clamp once.** Compute the uncapped answer, clamp, hand the excess to the rest in proportion, and stop.
  The second example in the statement shows the excess pushing another coordinate over its cap.
- **Fill the best strategy first.** With \(a = (4,3)\) and \(B = 5\), putting everything in the first earns
  \(4\sqrt5 = 8.94\); the optimum \((3.2, 1.8)\) earns 11.18. Diminishing returns reward spreading.
- Splitting in proportion to \(a_i\) instead of \(a_i^2\).
- Clamping and giving the excess to whoever has room without re-equalising marginal values: feasible, not optimal.
- Sorting by cap or by \(a_i\). The order in which caps bind is the order of \(\text{cap}_i / a_i^2\).

### Follow-ups an interviewer asks next
- Where else does this appear? (Power allocation across noisy channels, which gave water-filling its name;
  risk budgets under position limits; long-only minimum variance with weight caps.)
- Objective \(\sum_i a_i \ln x_i\) with caps? (Same argument: \(x_i = \min(\text{cap}_i, a_i/\lambda)\).)
- How does \(\lambda\) change with \(B\)? (It decreases: \(V\) is concave in \(B\). Its slope has a kink each time
  another cap starts to bind.)
- Can you avoid the sort? (Yes: find the breakpoint by selection on \(r_i\), as in a weighted median: expected \(O(n)\).)
