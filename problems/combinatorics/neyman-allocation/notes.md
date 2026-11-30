### The idea
Each part has a one-line inequality behind it, and the inequality tells you what the optimum looks like before you
compute anything. Equal parts maximise a product (AM-GM); effort proportional to \(\sqrt{c_i}\) minimises \(\sum c_i/x_i\)
(Cauchy-Schwarz); caps and integrality only change *how* you reach the equal-marginal-value point (KKT conditions,
greedy on decreasing marginal gains).

### Derivation
**1. Products.** If two parts satisfy \(a \ge b + 2\), replacing them by \(a - 1, b + 1\) multiplies the product by
\((a-1)(b+1)/(ab) = 1 + (a - b - 1)/(ab) > 1\). So the optimum has all parts within 1 of each other: \(q^{k-r}(q+1)^r\) with
\(q = \lfloor T/k \rfloor\), \(r = T \bmod k\). (With a free number of parts the answer uses 3's: \(e\) is the best real part size.)

**2. Neyman allocation.** Cauchy-Schwarz: \(\big(\sum\sqrt{c_i}\big)^2 = \big(\sum \sqrt{c_i/x_i}\sqrt{x_i}\big)^2 \le \sum\frac{c_i}{x_i}\sum x_i\), with equality iff
\(x_i \propto \sqrt{c_i}\). So without caps the minimum is \((\sum\sqrt{c_i})^2/B\). With caps, the Lagrangian \(\sum c_i/x_i + \lambda(\sum x_i - B)\) gives
\(c_i/x_i^2 = \lambda\) for every stratum below its cap and \(c_i/x_i^2 \ge \lambda\) at the cap, i.e.

$$x_i = \min\big(u_i,\ t\sqrt{c_i}\big), \qquad t = 1/\sqrt\lambda \text{ chosen so that } \sum_i x_i = B.$$

Sort strata by \(u_i/\sqrt{c_i}\): the capped ones are a prefix. Walk the prefix lengths until
\(t = (B - \sum_{\text{capped}}u_i)/\sum_{\text{free}}\sqrt{c_i}\) is consistent (no free stratum exceeds its cap). Or bisect on \(t\).

**3. Integers.** The \(x\)-th unit in stratum \(i\) lowers the objective by \(g_i(x) = c_i/(x(x-1))\), decreasing in \(x\). For a
separable objective with decreasing marginal gains, taking the \(B - n\) largest gains over all strata is optimal (any
other choice swaps a larger gain for a smaller one). Find the threshold gain by bisection: stratum \(i\) has
\(\#\{x \ge 2: x(x-1) < c_i/\lambda\}\) gains above \(\lambda\), an \(O(1)\) square root. Fill the last few units at the threshold.

### Sanity checks
- Costs \(1, 4, 9\) and \(B = 6\): \(x = (1, 2, 3)\), value \((1 + 2 + 3)^2/6 = 6\).
- A cap that binds pushes effort to the other strata in proportion to their \(\sqrt{c_i}\).
- For huge integer budgets the integer optimum is within \(O(1/\min x_i^2)\) (relative) of the continuous one: rounding
  costs only second order at an optimum.

### Usual mistakes
- Allocating proportionally to \(c_i\) (the variances) instead of \(\sqrt{c_i}\) (the standard deviations).
- Capping the strata that exceed their cap in the uncapped solution and then rescaling everything: after the caps,
  the free strata must be re-solved with the remaining budget, and that can push others over their caps.
- Rounding the continuous solution and stopping: the sum may be off, and the rounding has to follow marginal gains.
- One unit at a time with a heap when \(B = 10^{12}\).

### Follow-ups an interviewer asks next
- *Proportional versus Neyman allocation: how much variance does Neyman save?* The ratio
  \((\sum W_h\sigma_h)^2 / \sum W_h\sigma_h^2\), which is 1 only when all strata have the same \(\sigma_h\).
- *Different costs per unit in each stratum?* Minimise \(\sum c_i/x_i\) subject to \(\sum k_i x_i = B\): \(x_i \propto \sqrt{c_i/k_i}\).
- *Maximise \(\sum \log x_i\) (Kelly-like) under the same budget?* Equal allocation, by AM-GM; with weights \(w_i\), \(x_i \propto w_i\).
