### The idea
Moving the window one step changes only two of its values: one enters, one leaves. The mean and variance depend
on the window only through \(\sum x\) and \(\sum x^2\), and both can be patched in \(O(1)\). So the whole series
costs \(O(n)\) whatever the window length.

### Derivation
Keep \(S_1 = \sum x\) and \(S_2 = \sum x^2\) over the current window. On each step add the new value and its
square, subtract the one that fell out, then

$$m_t = \frac{S_1}{w}, \qquad s_t^2 = \frac{S_2 - S_1^2/w}{w-1}, \qquad z_t = \frac{x_t - m_t}{s_t}.$$

The same thing in a numerically kinder form updates the mean and the sum of squared deviations
\(M = \sum (x - m)^2\) directly. With \(d = x_{\text{new}} - x_{\text{old}}\):

$$m' = m + \frac{d}{w}, \qquad M' = M + d\,\big[(x_{\text{new}} - m') + (x_{\text{old}} - m)\big], \qquad s_t^2 = \frac{M'}{w-1}.$$

### Sanity checks
- A window of two always gives \(\pm 1/\sqrt2 \approx 0.707\) (or `None` on a tie).
- The newest point of a window can never score above \((w-1)/\sqrt{w}\): for \(w = 4\) that is 1.5 (reached by
  `[0, 0, 0, 1]`), for \(w = 20\) about 4.25. The value is part of its own window, which caps it.
- Shifting or rescaling the series (\(a + b\,x\), \(b > 0\)) leaves every z-score unchanged.

### Usual mistakes
- A centred window, or one that starts at \(t\): that uses future data. In a backtest it is look-ahead bias and the
  signal will look far better than it can ever trade.
- Population standard deviation (divisor \(w\)) where the sample one is asked for; the z-scores are then too large
  by \(\sqrt{w/(w-1)}\).
- Emitting numbers before the first full window, or dividing by a zero (or slightly negative, after rounding)
  variance.
- Recomputing each window: \(O(n\,w)\).

### When running sums lose precision
\(S_2 - S_1^2/w\) subtracts two large, nearly equal numbers when the level of the series is large compared with its
spread (prices near 5000 moving by 0.01), and errors also accumulate over millions of add-and-subtract steps.
Fixes: subtract a constant close to the data first (z-scores do not change), use the mean-and-deviation update
above, and recompute the window from scratch every so often (every \(w\) steps keeps the total at \(O(n)\)).

### Follow-ups an interviewer asks next
- Should today's value be inside its own window? (Excluding it, i.e. scoring \(x_t\) against the previous \(w\)
  values, removes the cap and reacts more to jumps; either is valid if stated.)
- How would you make it robust to outliers? (Rolling median and MAD, or winsorise the z-score.)
- What is the streaming version with no window buffer? (EMA of \(x\) and of \(x^2\): exponentially weighted mean
  and variance.)
- Rolling maximum or median in better than \(O(n\,w)\)? (Monotonic deque for the max; two heaps or an order
  statistic tree for the median.)
