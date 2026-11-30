### The idea
A pair \((i, j)\) with \(i < j\) looks like a two-dimensional search, but for a fixed selling time \(j\) the best
buying time is simply the cheapest price before \(j\). So sweep \(j\) from left to right and carry one number,
the lowest price so far. A quantity that summarises the whole past in \(O(1)\) is a **running aggregate**.

### Derivation
Let \(m_j = \min_{i < j} p_i\). The answer is \(\max_j (p_j - m_j)\), floored at 0, and \(m_{j+1} = \min(m_j, p_j)\)
updates in constant time. One pass, two variables.

**Which trade.** Carry the *index* of the running minimum, moving it only when a strictly lower price appears (so
it is the first occurrence of that low), and replace the best trade only on a strictly larger profit. The first
rule gives the earliest buy for each sell; the second keeps the earliest sell.

**Two trades.** Describe where you can be by a state, and keep the most cash achievable in each:

- \(h_1\): holding the first purchase;  \(d_1\): first trade closed;
- \(h_2\): holding the second purchase;  \(d_2\): second trade closed.

A new price \(p\) can move you one state along:

$$h_1 \leftarrow \max(h_1, -p), \quad d_1 \leftarrow \max(d_1, h_1 + p), \quad h_2 \leftarrow \max(h_2, d_1 - p), \quad d_2 \leftarrow \max(d_2, h_2 + p).$$

Start from \(h_1 = h_2 = -\infty\), \(d_1 = d_2 = 0\); the answer is \(d_2\). This is dynamic programming with four
states: \(O(n)\) time, \(O(1)\) space. With \(k\) trades it is \(2k\) states and \(O(nk)\).

### Sanity checks
- Monotone falling prices give 0 for every part; monotone rising prices give last minus first, and a second
  trade adds nothing.
- \(d_2 \ge d_1 \ge\) the one-trade answer: an extra option cannot hurt.
- In the two-trade recursion a same-tick sell and re-buy nets to zero, so "at or after" versus "strictly after"
  the first sale gives the same value.

### Usual mistakes
- `max(prices) - min(prices)`: the high may come before the low. `[10, 12, 4, 5.5]` gives 8 instead of 2.
- Comparing all pairs: \(O(n^2)\), about \(2 \times 10^{10}\) steps on the largest test.
- Updating the low *and* the best profit with the same price in the wrong order, which lets you buy and sell on
  the same tick (harmless here, wrong once a holding period or a fee is added).
- For two trades, taking the best single trade first and then the best one that does not overlap it. On
  `[1, 4, 2, 7]` the best single trade \((1 \to 7)\) makes 6 and leaves no room for another; splitting it at the
  dip makes \(3 + 5 = 8\).

### Follow-ups an interviewer asks next
- *Unlimited trades?* Sum every positive one-step change: \(\sum_t \max(p_t - p_{t-1}, 0)\).
- *A fee \(c\) per round trip?* Subtract \(c\) when you sell; the state machine is unchanged.
- *Short selling allowed, one trade?* The answer is the largest absolute move in either direction: run the same
  pass on \(-p\) too.
- *How is this related to maximum drawdown?* It is the same computation mirrored: drawdown is the largest
  peak-then-trough drop, this is the largest trough-then-peak rise.
