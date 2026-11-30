### The idea
A marketable buy trades at the ask, above the mid; a marketable sell trades at the bid, below it. So the side
of the mid a trade prints on tells you who crossed the spread. Only when the price sits exactly on the mid do
you fall back on a weaker clue, the direction of the last price move. The procedure is a state machine with
three pieces of state.

### Derivation
Carry `twice_mid` (bid + ask of the prevailing quote, or nothing yet), `last_price` and `last_label`.

- A quote replaces `twice_mid`.
- A trade at \(p\): if a quote exists and \(2p \ne\) `twice_mid`, the label is `"B"` when \(2p\) is larger and
  `"S"` when it is smaller. Otherwise, with no earlier trade the label is `"B"`; with one, compare \(p\) with
  `last_price`: higher `"B"`, lower `"S"`, equal `last_label`.
- Then set `last_price` and `last_label` from this trade, **whichever rule signed it**.

Comparing \(2p\) with bid + ask keeps everything in integers. Signed volume adds \(\pm\)size per trade; the
imbalance divides by the total size and lies in \([-1, 1]\).

### Sanity checks
- With a one-tick spread the mid is between ticks, so once a quote exists the tick rule never fires.
- With no quotes the output is the pure tick test: 10, 11, 11, 10 gives B, B, B, S.
- The last trade of the example is a zero tick after a trade the quote rule signed `"S"`. Copying that label
  gives `"S"`; looking back to the last price *change* (99 to 100) would give `"B"`.

### How this compares with the sources
- Max Dama's §7.7 code has the same quote rule and the same zero-tick rule (keep the previous trade's
  direction; the first trade is assumed to be a buy). It assumes the tape opens with one trade and then a
  quote; here any number of trades may come first, signed by the tick rule alone.
- Lee and Ready's original procedure compares each trade with the quote from at least five seconds earlier,
  because quotes were then often recorded ahead of the trades that caused them, and resolves a zero tick with
  the last **non-zero** price change rather than the previous trade's label.

### Usual mistakes
- Only the tick rule, or only "at the ask is a buy, at the bid is a sell", which mislabels trades inside the
  spread.
- Updating the previous price only for trades the tick rule signed.
- Testing "at the mid" in floating point.

### Follow-ups an interviewer asks next
- **How accurate is it?** Published checks against true signs put it at roughly 80 to 90 percent. The errors
  are trades inside the spread, stale quotes and midpoint fills.
- **What are the signs for?** Effective spreads and impact need them, and the slope of the mid change on
  signed volume is the usual price-impact coefficient (Kyle's lambda).
- **Does flow predict returns?** Signs are strongly autocorrelated because large orders are split, so recent
  imbalance predicts the next trade's sign and, weakly, the next mid move.
