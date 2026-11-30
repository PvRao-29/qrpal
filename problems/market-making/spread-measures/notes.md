### The idea
One trade, three reference points. Against the quotes you get the cost you were shown; against the mid at the
time you get the cost you paid; against the mid a little later you get what your counterparty earned. Sign
everything by the aggressor and the three line up in one identity.

### Derivation
Let \(d = \pm 1\) be the aggressor's sign, \(p\) the trade price, \(m\) the mid at the trade and \(m'\) the mid
later. In units of \(m\):

$$\text{quoted} = \frac{a - b}{m}, \qquad \text{effective} = \frac{2d\,(p - m)}{m}, \qquad
\text{realised} = \frac{2d\,(p - m')}{m}, \qquad \text{impact} = \frac{d\,(m' - m)}{m}.$$

Write \(p - m = (p - m') + (m' - m)\) and multiply by \(2d/m\):

$$\text{effective} = \text{realised} + 2 \times \text{impact}.$$

It is exact because all three use the same denominator. In half-spreads: what the aggressor paid over the mid
equals what the provider kept plus how far the mid moved.

### Sanity checks
- A trade at the ask or the bid has effective spread equal to the quoted spread. Inside the quotes it is
  smaller; through them it is larger.
- If the mid does not move, realised equals effective: the provider keeps everything.
- 99.98 at 100.02, a buy at the ask, mid later 100.015: \(4 = 1 + 2 \times 1.5\).
- The market maker who sold at \(p\) and marks the position at \(m'\) has made \(p - m'\) a share, which is
  half the realised spread. Half, because one trade is one side of a round trip.

### Usual mistakes
- Forgetting the factor of two, or applying it to the impact as well.
- Dropping the sign. A sell *above* the mid has a negative effective spread; \(|p - m|\) hides it.
- Dividing the realised spread by the later mid. The identity then holds only approximately.
- Reading a negative realised spread as an error. It means the mid moved by more than the half-spread.

### Follow-ups an interviewer asks next
- **Who earns the realised spread?** The liquidity provider, before fees and rebates. Under competition it
  only has to cover inventory and operating costs, so it is small.
- **What is the impact term?** Adverse selection: what informed flow takes back. In the Glosten-Milgrom model
  the whole spread is impact and the realised spread is zero.
- **What horizon for the later mid?** Long enough for the price to absorb the trade, short enough not to be
  swamped by unrelated moves: seconds to minutes in liquid names. Report several.
- **You do not know who initiated the trade?** Sign it from the tape: above the prevailing mid is a buy, below
  is a sell (the next problem).
