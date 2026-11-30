### The idea
A blotter in one contract boils down to two numbers: how many you hold and how much cash you have taken in.
Everything the interviewer can ask (P&L at a value, breakeven, average price) is a function of those two.

### Derivation
The customer buys \(q\) at \(p\): position \(-q\), cash \(+pq\). The customer sells: position \(+q\), cash
\(-pq\). Marking what is left at \(v\),

$$\text{pnl}(v) = \text{cash} + \text{position} \times v.$$

This is a straight line in \(v\) whose slope is your position, so it crosses zero at

$$v^* = -\,\frac{\text{cash}}{\text{position}}.$$

Skewed quote: centre \(c = \text{theo} - k \times \text{position}\), bid \(c - w/2\), ask \(c + w/2\).

### Sanity checks
- The five-trade game: sold at 86, 91 and 93 (cash \(+270\)), bought at 85 and 84 (cash \(-169\)). Position
  \(-1\), cash 101. At 90 the P&L is \(101 - 90 = 11\); the breakeven is 101.
- Pairing trades gives the same total. \((86-85) + (93-84) = 10\) realised and short one at 91, worth \(+1\) at
  90. First-in-first-out says 8 realised and short one at 93, worth \(+3\). The realised/unrealised split
  depends on the convention; the total does not.
- A flat book has P&L equal to cash wherever the contract settles.

### Usual mistakes
- Reading "B" from your own side. The customer's buy is your sale.
- Dividing by zero for the breakeven when flat.
- Skewing the wrong way. Long means both quotes go **down**.

### Follow-ups an interviewer asks next
- **Why move your market up after the customer buys?** They may know something, they would happily buy there
  again, and you are now short and want to attract a seller.
- **Why move more after the first trade than the fifth?** Early on, one trade is most of what you know. Once
  you have been both bought from and sold to, the customer's value is bracketed and your quotes can converge.
- **How big should the skew be?** Proportional to what the inventory risk costs you: position times variance
  of the value times risk aversion (Avellaneda-Stoikov: reserve at \(\text{theo} - q\,\gamma\,\sigma^2\,\tau\)).
- **What is your average price?** For the open position, \(-\)cash \(/\) position: the breakeven again.
