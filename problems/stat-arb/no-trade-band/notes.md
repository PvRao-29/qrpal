### The idea
Write \(W_t(s, x')\) for the value of ending the trade at \(x'\) in state \(s\): this period's reward plus the expected
value of the future. Then \(V_t(s, x) = \max_{x'} W_t(s, x') - c|x' - x|\). If \(W\) is concave in \(x'\), the marginal value
of one more unit is decreasing, so you buy while it exceeds \(c\), sell while the marginal value of one less unit
exceeds \(c\), and otherwise do nothing: a band, with trades to its nearest edge.

### Derivation
- Bellman: \(V_H = 0\); \(W_t(s, x') = x'\alpha_s - \gamma x'^2 + \sum_{s'}P_{ss'}V_{t+1}(s', x')\);
  \(V_t(s, x) = \max_{x'}\big[W_t(s, x') - c|x' - x|\big]\).
- Concavity is preserved: the reward is concave, an expectation of concave functions is concave, and
  \(\max_{x'}[W(x') - c|x' - x|]\) (a sup-convolution with the concave \(-c|\cdot|\)) is concave in \(x\), also on the integers.
- Band: \(x\) is a no-trade point iff \(W(x+1) - W(x) \le c\) and \(W(x-1) - W(x) \le c\) (at \(\pm M\) only one side applies).
  Because the increments of \(W\) decrease, the first condition holds from some \(x\) upward and the second up to some
  \(x\): an interval \([lo, hi]\). For \(x < lo\) every unit up to \(lo\) gains more than \(c\) and beyond it none does, so
  the trade goes exactly to \(lo\); symmetrically above.
- So \(V_t(s, x) = W_t(s, \mathrm{clip}(x)) - c|x - \mathrm{clip}(x)|\): \(O(SM)\) per period after the \(O(S^2M)\) expectation.
- One period, one state: \(W(x) = x\alpha - \gamma x^2\), buy condition \(\alpha - \gamma(2x+1) \le c\), sell condition
  \(\gamma(2x-1) - \alpha \le c\): \(x \in \big[\frac{\alpha - c - \gamma}{2\gamma}, \frac{\alpha + c + \gamma}{2\gamma}\big]\), i.e.
  \([3, 7]\) for \(\alpha = 1\), \(\gamma = 0.1\), \(c = 0.3\).

### Sanity checks
- \(c = 0\): the band shrinks to the maximiser of \(W\) (the target).
- The band widens with \(c\) and narrows with \(\gamma\) (half-width about \(c/2\gamma\) when the signal is fully persistent).
- A fast-reverting signal pulls the bands of extreme states toward zero: the position must be useful across the
  states the signal will visit while you hold it.

### Usual mistakes
- Leaving the position out of the state (the cost makes yesterday's position matter).
- Trading to the target instead of the band edge.
- Treating the band as \(\pm c\) around the target in position units: the width depends on how fast the marginal
  value falls (\(2\gamma\) per unit here), not on \(c\) alone.
- Breaking exact ties toward trading, which makes the band look narrower than it is.

### Follow-ups an interviewer asks next
- *Infinite horizon?* Add a discount factor and iterate to a fixed point (value iteration); the bands converge to a
  stationary band per state.
- *Quadratic costs instead?* No band at all: you always trade a fraction of the way to an aim portfolio (partial
  adjustment), the classic result for quadratic costs.
- *Continuous positions?* The same structure: the band is where \(|\partial W/\partial x| \le c\).
