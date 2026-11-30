### The idea
A call struck at \(K\) is the simplest function with a kink: slope 0 to the left of \(K\), slope 1 to the right. So
adding \(w\) calls at \(K\) changes the slope of a portfolio's payoff by \(w\) exactly at \(K\) and nowhere else.
Any piecewise-linear payoff is a starting value, a starting slope, and a list of slope changes, so it is a bond, some
stock and a strip of calls. The replication is static: you set it up once and never trade again.

### Derivation
With slopes \(s_0, \dots, s_{m-1}\) on the segments and \(s_m\) beyond the last point,

$$f(S) = f(0) + s_0 S + \sum_{i=1}^{m} (s_i - s_{i-1}) \max(S - x_i, 0).$$

Check: on \([x_{k}, x_{k+1}]\) the slope is \(s_0 + \sum_{i \le k}(s_i - s_{i-1}) = s_k\), and the value at 0 is
\(f(0)\). Price by linearity: \(f(0)e^{-rT} + s_0 S e^{-qT} + \sum_i w_i C(x_i)\).

With puts, start from the right: \(f(S) = (f(x_m) - s_m x_m) + s_m S + \sum_i (s_i - s_{i-1})\max(x_i - S, 0)\). The
option weights are the same slope changes; the bond and stock legs absorb the difference
\(\max(S - K, 0) - \max(K - S, 0) = S - K\).

### Sanity checks
- A butterfly \(95/100/105\) is \(+1, -2, +1\) calls: slope changes \(+1, -2, +1\).
- A straddle at 100 is two calls, minus one share, plus 100 bonds; or one call and one put.
- A smooth payoff is the limit of this: \(f(S) = f(0) + f'(0)S + \int f''(K)\max(S - K, 0)\,dK\), the
  Carr–Madan formula behind variance swaps and Breeden–Litzenberger densities.

### Usual mistakes
- Using the slope itself as the weight instead of the change in slope.
- Forgetting the bond (the value at zero) or the stock (the first slope): a payoff that is not zero at the origin
  needs cash.
- Dropping the strike where the slope does not change, then misaligning the weights with the strikes.

### Follow-ups an interviewer asks next
- *A digital?* Not piecewise linear (it jumps); approximate with a tight call spread, \(1/\varepsilon\) calls each
  side.
- *What if a payoff has a kink at a strike with no listed option?* You cannot replicate it exactly; interpolate
  the price and say which way you are exposed.
- *Why is the replication model-free but the price not?* The weights are fixed by the payoff alone; the price
  depends only on market call prices, so any model calibrated to those calls gives the same price.
