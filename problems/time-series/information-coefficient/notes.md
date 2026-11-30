### The idea
The information coefficient is just a correlation, used as the unit of signal quality: how much of what happens
next does the signal line up with? The substance is in the conventions: which return is paired with which signal
value, raw values or ranks, and how the number fades as you look further ahead.

### Derivation
**Pearson.** With deviations \(a_i = s_i - \bar s\) and \(b_i = r_i - \bar r\),

$$\mathrm{IC} = \frac{\sum a_i b_i}{\sqrt{\sum a_i^2 \,\sum b_i^2}}.$$

**Spearman.** The same formula on the ranks. Without ties both rank lists are permutations of \(1..n\) and it
collapses to \(1 - 6\sum d_i^2 / (n(n^2-1))\). With ties the rank variances shrink and the shortcut is wrong, so
correlate the average ranks. For `[1, 2, 2, 3]` against `[1, 3, 2, 4]`: ranks \((1, 2.5, 2.5, 4)\) and
\((1, 3, 2, 4)\), deviations from 2.5 give \(\sum ab = 4.5\), \(\sum a^2 = 4.5\), \(\sum b^2 = 5\), so
\(\rho = 4.5/\sqrt{22.5} = \sqrt{0.9} \approx 0.9487\) (the shortcut says 0.95).

**Decay.** \(\mathrm{IC}(\ell)\) pairs \(\text{signal}_t\) with \(\text{returns}_{t+\ell}\), which leaves \(n - \ell\)
pairs.

### Sanity checks
- IC is unchanged by rescaling either side (\(a + b\,x\), \(b > 0\)); rank IC by **any** increasing transform.
- Regressing returns on the signal gives \(R^2 = \mathrm{IC}^2\). An IC of 0.05 explains 0.25% of the variance.
- Noise level: the standard error is about \(1/\sqrt{n}\), so \(t \approx \mathrm{IC}\sqrt{n}\). An IC of 0.03 needs
  roughly 4,400 independent observations to reach two standard errors.
- Fundamental law of active management: \(\mathrm{IR} \approx \mathrm{IC}\sqrt{\text{breadth}}\). An IC of 0.05 over
  1,000 independent bets a year is an information ratio near 1.6.

### Usual mistakes
- Misalignment: pairing the signal with a return that overlaps the time the signal was computed. That is
  look-ahead, and it inflates the IC enormously.
- Ranking ties by order of appearance, or using the \(6\sum d^2\) shortcut when there are ties.
- Shifting the wrong series in the decay, which measures returns predicting the signal.
- Forgetting that fewer pairs remain at longer lags, so the far end of the curve is noisier.

### Follow-ups an interviewer asks next
- Why look at rank IC at all? (Pearson is a sum of products, so a few extreme returns can set its size and sign.
  Ranks cap each observation's influence. If Pearson is much larger than rank IC, the edge lives in a few outliers.)
- How do you choose a holding period from the decay curve? (Expected profit per unit of signal accumulates like
  \(\sum_{\ell \le H} \mathrm{IC}(\ell)\) while trading costs are paid per rebalance: hold until the marginal lag no
  longer pays for itself. A curve that dies in one step needs fast, cheap execution.)
- What does EMA-smoothing the signal do to the curve? (Lowers the first lag a little, lifts the later ones:
  the peak moves out and turnover falls.)
- Why is realised IR below \(\mathrm{IC}\sqrt{\text{breadth}}\)? (Bets are correlated, so effective breadth is far
  smaller than the count; constraints and costs take more.)
