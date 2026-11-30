### The idea
With the signal, you face a different race for every value of \(y\), with win probabilities \(p(x \mid y)\) and the
same odds. Proportional betting is optimal in each of them. The odds enter both growth rates through the same term
\(\sum_x p(x)\log_2 o_x\), so they cancel, and what is left is the expected log ratio of the conditional to the
marginal: the mutual information.

### Derivation
Without \(Y\): \(W^* = \sum_x p(x)\log_2\big(p(x)\,o_x\big)\). With \(Y\), betting \(b(x \mid y) = p(x \mid y)\):
$$W^*_{X\mid Y} = \sum_{x,y} p(x,y)\log_2\big(p(x\mid y)\,o_x\big).$$
Subtracting, and using \(\sum_y p(x, y) = p(x)\) for the odds term,
$$\Delta W = \sum_{x,y} p(x,y)\log_2\frac{p(x\mid y)}{p(x)} = I(X;Y) = H(X) - H(X\mid Y).$$

**Misread tip.** Betting \(q(x \mid y)\) instead, \(W = W^*_{X\mid Y} - \sum_y p(y)\,D\big(p(\cdot\mid y)\,\|\,q(\cdot\mid y)\big)\), so
$$\text{gain} = I(X;Y) - E_Y\Big[D\big(p(\cdot\mid Y)\,\|\,q(\cdot\mid Y)\big)\Big],$$
negative exactly when the average divergence of your reading from the truth exceeds the information in the tip.
Ignoring the tip is the special case \(q(\cdot \mid y) = p(\cdot)\), whose average divergence is \(I(X;Y)\) itself.

**Computing.** Use \(I = \sum p(x,y)\log\frac{p(x,y)}{p(x)p(y)}\) over the positive cells; never difference two
doubling rates when the gain is small.

### Sanity checks
- Independent \(X, Y\): gain 0. A tip that names the winner: gain \(H(X)\); at fair 2-for-1 odds on two horses that
  takes the growth rate from 0 to 1 bit, i.e. wealth doubles every race.
- A tip that is right with probability \(a\) on two equally likely horses: \(1 - H_2(a)\) bits; 0.19 at \(a = 0.75\),
  only 0.03 at \(a = 0.6\). Mild edges carry very little information.
- The gain is the same at any odds, even unfair ones: the odds set the level of the growth rate, not the value of
  the information.

### Usual mistakes
- Computing the expected profit of the tip instead of its effect on log growth.
- Forgetting to weight each signal's race by \(p(y)\), or normalising the table by rows instead of by its total.
- Swapping the indices of `belief` and `joint`.
- Treating a confident belief as harmless: a near-zero bet on a horse that can win costs \(p\log(p/q)\), which is
  unbounded as \(q \to 0\).

### Follow-ups an interviewer asks next
- *Two independent tips?* \(I(X; Y_1, Y_2) = I(X;Y_1) + I(X;Y_2 \mid Y_1)\): the second tip is worth only what it adds
  given the first, which can be more or less than \(I(X;Y_2)\).
- *A garbled tip \(Z\) computed from \(Y\)?* Data processing: \(I(X;Z) \le I(X;Y)\), so processing a signal can never
  raise its value, only make it usable.
- *With a cash option and a track take?* The gain is no longer exactly \(I(X;Y)\), but it is still nonnegative
  (the optimal value is convex in the probabilities).
- *A market analogue?* For a log-optimal investor in a market of Arrow-Debreu securities the same identity holds:
  information about the state is worth its mutual information in growth rate.
