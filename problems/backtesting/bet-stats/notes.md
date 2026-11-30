### The idea
A position series is a sequence of signs. Collapse it into runs of equal non-zero sign and every statistic here
is a count or an average over those runs. The only real decision is the definition: a bet is one continuous
stretch on one side of the market, however many times it is resized.

### Derivation
Scan once, remembering the previous sign \(s_{t-1}\) (zero before the start). A new bet begins at \(t\) exactly when

$$s_t \ne 0 \quad\text{and}\quad s_t \ne s_{t-1},$$

which covers both entering from flat and flipping sides. Every period with \(s_t \ne 0\) extends the current bet's
length by one and adds \(\text{position}_t \times r_t\) to its PnL. With \(B\) bets:

$$\text{average holding} = \frac{\#\{t : s_t \ne 0\}}{B}, \qquad \text{ratio of longs} = \frac{\#\text{long bets}}{B}, \qquad \text{hit ratio} = \frac{\#\{\text{bets with PnL} > 0\}}{B}.$$

For concentration, the weights \(w_t = r^+_t/\sum_s r^+_s\) sum to 1, so \(\sum_t w_t^2\) lies between \(1/T\) (all
equal) and 1 (one return is everything). Subtracting \(1/T\) and dividing by \(1 - 1/T\) rescales it to \([0, 1]\).
An equivalent form is \(h^+ = \big(E[(r^+)^2]/E[r^+]^2 - 1\big)/(T - 1)\).

### Sanity checks
- The example has 4 bets but 7 position changes. Counting trades would nearly double the apparent number of
  independent decisions.
- Weights 0.625, 0.125, 0.125, 0.125 give \(h^+ = 0.25\); one 20% day among four 0.1% days gives 0.95.
- \(1/\sum w_t^2\) is the effective number of winning periods. For i.i.d. Gaussian returns
  \(h^+ \approx (\pi/2 - 1)/T \approx 0.57/T\), so judge a value against \(1/T\), not against 1.

### Usual mistakes
- Treating every resize, or every trade, as a new bet.
- Missing a flip: long straight to short is two bets even with no flat period between them.
- Computing the ratio of longs or the hit ratio over periods instead of over bets.
- Forgetting the position's sign and size in the bet PnL: a short bet wins when returns are negative.

### Follow-ups an interviewer asks next
- Why do bets matter more than trades? (The significance of a hit ratio depends on the number of independent
  decisions. 50 bets at 60% is about 1.4 standard errors from a coin flip, whatever the trade count.)
- Can turnover be high with few bets? (Yes: constant resizing inside one bet, or a few flips between maximum long
  and maximum short.)
- A 40% hit ratio and still profitable? (Fine if winners are larger than losers, as in trend following. Look at
  the average PnL of hits and misses.)
- What does a high \(h^+\) tell you? (The PnL came from a handful of periods: check whether those are outliers
  the strategy could not have been sized for, and whether the result survives removing them.)
