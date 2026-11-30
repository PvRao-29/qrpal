### The idea
The cost of a marketable order is the area under the book's supply curve. The average price is a running
weighted mean that only gets worse as you go deeper, so "the largest size within a limit" is a single crossing
that you can find level by level.

### Derivation
Keep the cost \(C\) and quantity \(Q\) so far. Each level adds \(p_k \times \min(\text{size}_k,
\text{remaining})\), and the average is \(C/Q\). For a buy, slippage is \(10^4\,(C/Q - m)/m\); flip the sign
for a sell.

Slippage \(\le L\) means the average is no worse than \(P^* = m\,(1 \pm L/10^4)\). A level priced no worse than
\(P^*\) can be taken whole. At a level priced worse than \(P^*\), taking \(x\) keeps the average at \(P^*\) when

$$\frac{C + p_k\,x}{Q + x} = P^* \quad\Longrightarrow\quad x = \frac{P^* Q - C}{p_k - P^*}.$$

The numerator is the credit earned on the cheaper levels; the denominator is what each extra unit overspends.
If \(x\) is below the level's size the answer is \(Q + x\); otherwise take the level and repeat.

### Sanity checks
- One lot pays the half-spread: 50 bp in the example. No tighter limit buys anything.
- 400 lots cost 75 bp: 50 of spread and 25 of depth.
- Limit 90 bp: the average may reach 100.9. Two levels average 100.8, a credit of \(500 \times 0.1 = 50\), spent
  at \(102 - 100.9 = 1.1\) a lot: 45.45 more lots, although each of them costs 200 bp at the margin.

### Usual mistakes
- Stopping at the first level whose **price** breaches the limit. The limit is on the average.
- Getting the sign wrong for sells (a lower price is worse).
- Reporting the requested quantity when the book ran out, or dividing by zero when nothing filled.

### Follow-ups an interviewer asks next
- **Why not send the whole order at once?** You pay the full depth cost and show your hand. Slicing (TWAP,
  VWAP) lets the book refill, at the price of time risk and alpha decay.
- **What is the participation rate?** Your volume divided by the market's over the same interval. Impact rises
  with it.
- **Is cost linear in size?** In a book with equal size at every tick, yes. Measured impact is concave, closer
  to a square root, because liquidity refills as you trade.
