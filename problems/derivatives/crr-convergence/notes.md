### The idea
On a CRR tree the terminal log-prices sit on a grid of spacing \(2\sigma\sqrt{\Delta t}\), and the payoff is
evaluated only on that grid. The tree's distribution converges to the lognormal (central limit theorem), so the
price converges; but the kink of the payoff can sit on a node or between two nodes, and which one it is changes
with \(n\). That is the wobble: an \(O(1/n)\) error whose coefficient oscillates with the strike's position in the grid.

### Derivation
\(p\) is fixed by matching the one-step forward: \(puS + (1-p)dS = Se^{(r-q)\Delta t}\). It lies in \((0, 1)\) iff
\(d < e^{(r-q)\Delta t} < u\), i.e. iff \(|r - q|\sqrt{\Delta t} < \sigma\) roughly: few steps, low vol and a large carry
break it. The European price is the binomial expectation

$$V_n = e^{-rT}\sum_{j=0}^{n}\binom{n}{j}p^j(1-p)^{n-j}\,g(Su^{2j-n}),$$

an \(O(n)\) sum (in log space for large \(n\)). Backward induction gives the same number in \(O(n^2)\), and is the
version that extends to American exercise. The error has a leading term
\(c(\theta)/n\), where \(\theta\in[0, 1)\) is the fractional position of \(\ln K\) between neighbouring terminal nodes.
At the money \(\theta\) is 0 for even \(n\) and \(\tfrac12\) for odd \(n\), and \(c\) has opposite signs there.

### Sanity checks
- Textbook case, \(n = 100\): 10.4306 vs 10.4506 (error \(-0.020\)); \(n = 101\): error \(+0.017\). The average of the
  two is off by 0.0013, a fifteenth of either.
- Quadrupling \(n\) divides the error by about 4.
- With \(r = q = 0\), \(u = 1.25\): one step gives \(100/9\), the replicating answer.

### Usual mistakes
- Drift in \(u\) and \(d\) but also in \(p\) (double counting), or forgetting \(q\) in \(p\).
- Not checking \(0 < p < 1\): a negative probability silently gives a negative price for some payoffs.
- Concluding "the tree has converged" from two consecutive \(n\) that bracket the answer on opposite sides.
- Computing \(\binom{n}{j}p^j(1-p)^{n-j}\) directly at \(n = 2000\): it overflows; use logs or a recursion.

### Follow-ups an interviewer asks next
- *How do you get smooth convergence?* Put the strike on a node (adjust the grid), average \(n\) and \(n + 1\), use
  Leisen–Reimer (which matches the normal cdf at the strike and is close to second order), or smooth the payoff
  in the last step with the Black–Scholes value (BBS) and Richardson-extrapolate.
- *Is a trinomial tree better?* Same order, smaller constant; it is an explicit finite-difference scheme.
- *Why does the American put converge worse?* The exercise boundary adds another non-smooth feature that moves
  relative to the grid.
