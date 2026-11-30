### The idea
The EMA is a weighted average of the whole past whose weights fall off geometrically, yet it needs only one stored
number. Everything about it (half-life, lag, the irregular-time version) follows from unrolling the recursion and
reading off the weights.

### Derivation
Write the update as \(e_t = (1-\alpha)\,e_{t-1} + \alpha x_t\) and substitute repeatedly:

$$e_t = \alpha\sum_{k=0}^{t-1}(1-\alpha)^k x_{t-k} + (1-\alpha)^t x_0 .$$

The value \(k\) steps back has weight \(\alpha(1-\alpha)^k\); the weights sum to 1; each step multiplies every old
weight by \(1-\alpha\).

**Half-life.** A weight halves after \(h\) steps when \((1-\alpha)^h = \tfrac12\):

$$\alpha = 1 - 2^{-1/h}.$$

**Irregular times.** Let weights decay continuously, by \(e^{-\Delta/\tau}\) over a gap \(\Delta\). The old average
keeps that fraction and the new point takes the rest, \(w = 1 - e^{-\Delta/\tau}\). On an even grid this is the
ordinary EMA with \(\alpha = 1 - e^{-\Delta/\tau}\), and the half-life is \(\tau\ln 2\) in time units. It is also the
exact solution of \(de/dt = (x - e)/\tau\) with the new value held over the gap. Since \(1 - e^{-u} = u - u^2/2 +
\dots\), the shortcut \(w = \Delta/\tau\) is the first-order term.

### Sanity checks
- \(\alpha = 1\): no smoothing. \(\alpha \to 0\): the average never leaves \(x_0\).
- The average age of the data in an EMA is \(\sum_k k\,\alpha(1-\alpha)^k = (1-\alpha)/\alpha\). That is its **lag**:
  on a steady trend the EMA settles to trailing the input by exactly that many steps. A simple moving average of \(N\) points
  has average age \((N-1)/2\), so the two match when \(N = 2/\alpha - 1\), i.e. \(\alpha = 2/(N+1)\).
- Smoothing white noise multiplies its variance by \(\alpha/(2-\alpha)\).
- For large \(h\), \(\alpha \approx \ln 2/h\). At \(h = 10\): exact 0.0670, approximation 0.0693.

### Usual mistakes
- Starting from \(e_0 = 0\) (or \(\alpha x_0\)) instead of \(x_0\), which biases the start toward zero.
- Using \(\alpha = 1/h\) or \(2/(h+1)\) for a half-life: those are a mean-age and a window convention.
- The linear shortcut \(\Delta/\tau\) on irregular data. After a gap longer than \(\tau\) the weight exceeds 1 and
  the "average" overshoots the new observation.

### Follow-ups an interviewer asks next
- Why does smoothing move a signal's best forecasting horizon further out? (It averages away fast noise and adds a
  lag of \((1-\alpha)/\alpha\): less turnover and more time to act, traded against responsiveness.)
- How do you remove the start-up bias if you must start at 0? (Divide by \(1 - (1-\alpha)^{t+1}\).)
- How do you get an exponentially weighted variance? (Run an EMA of \(x^2\), or of squared deviations from the EMA.)
- Why is the EMA cheap to run live? (\(O(1)\) time and memory per tick; the weights are memoryless, like the
  exponential distribution.)
