### The idea
The only state is the current total \(t\). Its value is the better of "stop and take \(t\)" and "roll, then
play on optimally". Totals above the limit are worth 0, so fill the table in from the limit downwards.

### Derivation
$$V(t) = \max\Big(t,\ \frac1s \sum_{j=1}^{s} V(t+j)\Big), \qquad V(t) = 0 \text{ for } t > L,$$

and the answer is \(V(0)\).

**The stopping rule.** Compare stopping at \(t\) with rolling exactly once more. Let \(m = \min(s, L - t)\) be
the number of faces that do not bust. One more roll is worth \(\frac1s\big(mt + \frac{m(m+1)}{2}\big)\), so its
gain over stopping is

$$\frac1s\Big(\frac{m(m+1)}{2} - (s-m)\,t\Big).$$

As \(t\) rises, \(m\) falls and \((s-m)\,t\) rises, so once this gain is \(\le 0\) it stays \(\le 0\) at every higher
total. Totals only go up, so from such a total you never return to one where rolling pays. That makes the
one-roll look-ahead rule optimal:

$$k = \min\Big\{\,t : \tfrac{m(m+1)}{2} \le (s-m)\,t\,\Big\}.$$

For a d6 with \(L = 10\): at 5, \(m = 5\) and \(15 > 5\), roll; at 6, \(m = 4\) and \(10 \le 12\), stop.

### Sanity checks
- Limit 10, d6: stop at 6 or more, value \(\tfrac{40817}{5832} \approx 6.9988\), bust probability about 5%.
- If \(t \le L - s\) no face can bust, so you always roll. If \(L - s + 1 \ge \tfrac{s(s-1)}{2}\) (for a d6,
  \(L \ge 20\)) you stop as soon as a bust becomes possible, so you never bust.
- Large limits: you stop at the first total \(\ge L - s + 1\), overshooting it by \(\tfrac{s-1}{3}\) on average, so
  \(V \approx L - \tfrac{2(s-1)}{3}\). A d6 with \(L = 100\) gives \(96.67\).

### Usual mistakes
- "Stop as soon as a bust is possible" for every limit. With \(L = 10\) and a total of 5, a 6 busts, yet rolling
  is still right.
- Comparing \(t\) with \(t + 3.5\) and forgetting that busting loses the whole total, not just the roll.
- Deciding ties with floats. At \(L = 5\) and \(L = 20\) (d6) rolling and stopping are exactly equal at the threshold.

### Follow-ups an interviewer asks next
- Why is looking one roll ahead enough? (The stop region is closed under play: the "monotone case" of optimal
  stopping. In general you must compare with \(V\), not with one more roll.)
- Variant: a roll of 6 wipes out the total and ends the game, other faces add; no limit. (Gain from a roll is
  \(\tfrac16(15 - t)\): stop at 15 or more; the game is worth about 6.15.)
- How does the value change if you are risk-averse? (Maximise \(E[u(\text{total})]\): same recursion with \(u(t)\)
  in place of \(t\); the threshold drops.)
