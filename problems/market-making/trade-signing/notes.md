### The idea
A marketable buy trades at the ask, which is above the mid; a marketable sell trades at the bid, below it. So
the side of the mid a trade prints on tells you who crossed the spread. Only when the price sits exactly on the
mid do you fall back on the weaker clue, the direction of the last price move. The whole procedure is a state
machine with three pieces of state.

### Derivation
Carry `twice_mid` (bid + ask of the prevailing quote, or nothing yet), `last_price` and `last_label`. For each
event:

- a quote: replace `twice_mid`;
- a trade at \(p\): if a quote exists and \(2p \ne\) `twice_mid`, the label is `"B"` when \(2p >\)
  `twice_mid` and `"S"` otherwise. Else if there is no earlier trade the label is `"B"`. Else compare \(p\)
  with `last_price`: higher `"B"`, lower `"S"`, equal `last_label`. Then set `last_price` and `last_label`
  from this trade, **whichever rule signed it**.

Comparing \(2p\) with bid + ask keeps everything in integers. Signed volume adds \(+\)size or \(-\)size per
trade, and the imbalance divides by the total size, so it lies in \([-1, 1]\).

### Sanity checks
- With a one-tick spread the mid is between ticks, so once a quote exists the tick rule never fires.
- With no quotes at all the output is the pure tick test: 10, 11, 11, 10 gives B, B, B, S.
- In the example the last trade is a zero tick whose previous trade was signed `"S"` by the quote rule on an
  unchanged price. Copying that label gives `"S"`; looking back to the last price *change* (99 to 100) would
  give `"B"`.

### How this compares with the sources
- Max Dama's §7.7 code uses the same quote rule and the same zero-tick rule (keep the previous trade's
  direction, first trade assumed to be a buy). It assumes the tape opens with exactly one trade and then a
  quote; here any number of trades may come first, signed by the tick rule alone.
- Lee and Ready's original procedure differs in two ways. It compares each trade with the quote from at least
  five seconds earlier, because quotes were then often recorded ahead of the trades that caused them. And its
  tick test resolves a zero tick with the last **non-zero** price change, not the previous trade's label.

### Usual mistakes
- Using only the tick rule, or only "at the ask is a buy, at the bid is a sell", which leaves trades inside
  the spread unsigned.
- Updating the previous price only for trades the tick rule signed.
- Testing "at the mid" in floating point.

### Follow-ups an interviewer asks next
- **How accurate is it?** Published checks against data with true signs put it at roughly 80 to 90 percent.
  The errors are trades inside the spread, stale quotes and midpoint fills.
- **What are the signs for?** Effective spreads and impact need them, and the slope of the mid change on
  signed volume is the usual price-impact coefficient (Kyle's lambda).
- **Does flow predict returns?** Signs are strongly autocorrelated because large orders are split, so recent
  imbalance predicts the next trade's sign and, weakly, the next mid move.
- **The feed gives an aggressor flag?** Use it. Inference is for data that does not.
