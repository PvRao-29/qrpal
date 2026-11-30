### The idea
The quote that disappears first decides where the mid goes next. A thin offer next to a thick bid will probably
be lifted before the bid is hit, so the price is "really" nearer the ask. Weighting each price by the size on
the other side says exactly that.

### Derivation
With bid \(P_b\) for \(Q_b\) and ask \(P_a\) for \(Q_a\), treat \(w = Q_b/(Q_b + Q_a)\) as a rough probability
that the ask is the side that gives way. The expected next price is

$$\text{micro} = w P_a + (1-w) P_b = \frac{P_b Q_a + P_a Q_b}{Q_a + Q_b}.$$

Write \(I = (Q_b - Q_a)/(Q_b + Q_a)\). Then \(w = (1+I)/2\), and

$$\text{micro} = P_b + (P_a - P_b)\,\frac{1+I}{2} = \text{mid} + I\cdot\frac{P_a - P_b}{2}.$$

The microprice is the mid shifted by \(I\) half-spreads.

### Sanity checks
- \(I = 0\) gives the mid and \(I = \pm 1\) gives the ask or the bid, so it never leaves the spread.
- 300 bid at 100, 100 offered at 101: \(I = 0.5\), so \(100.5 + 0.5 \times 0.5 = 100.75\).
- Doubling both sizes changes nothing. That is why you normalise: the raw difference \(Q_b - Q_a\) is large
  whenever the book is large, which says nothing about direction.

### Usual mistakes
- Weighting each price by its **own** size, which pulls fair value toward the heavy side: the wrong direction.
- Returning a number for an empty book. \(0/0\) is undefined.
- Treating \(w\) as an exact probability. It is a heuristic.

### Follow-ups an interviewer asks next
- **Is \(Q_b/(Q_b+Q_a)\) really the chance of an up-tick?** Only in a toy model where one queue's loss is the
  other's gain (gambler's ruin). If the queues diffuse independently it is \(\tfrac{2}{\pi}\arctan(Q_b/Q_a)\):
  same sign, more extreme.
- **Why not just buy when the bid is heavy?** Joining the bid puts you at the back of the long queue, and the
  ask usually goes first. Lifting the ask costs a half-spread, the most the signal is ever worth.
- **So where is it used?** As the fair value you quote around, to decide whether to cross or wait, and as a
  feature for a correlated instrument.
- **How would you sharpen it?** Scale by typical traded volume, smooth it, add deeper levels and recent trade
  signs, then calibrate by regression.
