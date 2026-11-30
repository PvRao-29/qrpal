### The idea
The value of an American option is the value of the best stopping rule. On a tree that is a finite problem solved
backwards: at the last step the option is worth its payoff; at each earlier node it is worth the larger of
exercising now and the discounted expectation of next step's values. Because the put pays a fixed \(K\) when
exercised, exercising early converts the option into cash that earns interest; when the stock is low enough, that
interest beats the remaining optionality.

### Derivation
\(V_{i,j} = \max\big(K - S_{i,j},\ e^{-r\Delta t}[pV_{i+1,j+1} + (1-p)V_{i+1,j}]\big)\), with \(V_{n,j} = (K - S_{n,j})^+\). This is the
Snell envelope of the payoff: the smallest supermartingale (after discounting) that dominates it, and the first
time it touches the payoff is an optimal stopping time. Deep in the money (all successors in the money), the
continuation is \(e^{-r\Delta t}K - e^{-q\Delta t}S\), so exercise wins iff \(K(1 - e^{-r\Delta t}) > S(1 - e^{-q\Delta t})\): always
when \(q = 0\) and \(r > 0\), which is why the region reaches down to zero. The boundary is the top of that region.

### Sanity checks
- The classic case \(S = K = 50\), \(r = 10\%\), \(\sigma = 40\%\), five months: 4.49 with 5 steps, 4.28 converged; the European
  put is about 4.08, so early exercise is worth 0.2.
- At \(S = 40\), \(K = 100\), \(r = 10\%\) the put is worth exactly 60: exercise at once.
- The boundary rises towards \(K\) as expiry nears and falls as the dividend yield rises (dividends make waiting
  more attractive for a put). On the tree it zig-zags because only every other price level is a node at each step.

### Usual mistakes
- Comparing the exercise value with the *undiscounted* continuation, or applying the max only at the root.
- Using the European price as the continuation value at each node (the continuation must itself be American).
- Exercising on ties: with \(r = 0\) deep nodes have intrinsic equal to continuation in exact arithmetic, and
  floating point decides arbitrarily; define the rule (here: strictly greater).
- Expecting a smooth boundary from a tree.

### Follow-ups an interviewer asks next
- *Why never exercise an American call on a non-dividend stock?* \(C \ge S - Ke^{-rT} > S - K\): it is always worth
  more alive than exercised.
- *The perpetual American put?* \(V(S) = (K - S^*)(S/S^*)^{-2r/\sigma^2}\) for \(S > S^*\), with \(S^* = \dfrac{K}{1 + \sigma^2/(2r)}\).
- *How else?* Finite differences with a projection (\(V \ge\) payoff) at each step, Longstaff–Schwartz on simulated
  paths, or integral equations for the boundary.
