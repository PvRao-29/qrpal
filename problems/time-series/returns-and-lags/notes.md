### The idea
Nothing here is hard to compute; everything is about **when** a number is known. Store each value at the index of
the time it becomes available. Then a lag (`lagged`) can only ever show you the past, and the one object that
looks into the future, the forward return, is used only as the target you are trying to predict.

### Derivation
**Returns.** Period \(t\) runs from close \(t-1\) to close \(t\): \(R_t = P_t/P_{t-1} - 1\) and
\(\ell_t = \ln(P_t/P_{t-1}) = \ln(1 + R_t)\), both stored at \(t\).

**Several periods.** Wealth multiplies, so simple returns compound and log returns add:

$$1 + R_{t \to t+h} = \frac{P_{t+h}}{P_t} = \prod_{j=1}^{h}(1 + R_{t+j}), \qquad \ln\frac{P_{t+h}}{P_t} = \sum_{j=1}^{h}\ell_{t+j}.$$

**Forward return.** `forward_returns(p, h)[t]` is the backward \(h\)-period return that becomes known at
\(t + h\), moved back to \(t\). With \(h = 1\) it is `simple_returns` shifted one step **earlier**:
`forward[t] = simple[t + 1]`. A signal that uses data up to close \(t\) is scored against `forward[t]`; pairing it
with `simple[t]`, the return it has already seen, is look-ahead.

### Sanity checks
- Up 100% then down 50% is flat: the simple returns sum to \(+50\%\), the log returns \(\ln 2 - \ln 2\) to 0.
- For small moves \(\ell \approx R - R^2/2\): a 1% simple return is a 0.995% log return. The average log return
  sits about \(\sigma^2/2\) below the average simple return.

### Usual mistakes
- Dropping the leading `None` (returning \(n - 1\) values). Every later index is then off by one.
- Shifting the wrong way. In pandas, `shift(1)` lags (safe) and `shift(-1)` leads (the future).
- Computing a moving average or z-score through \(t\) and comparing it with the return that **ended** at \(t\):
  the signal already contains that return, and the correlation looks impressive and is useless.
- Summing simple returns over several periods, or averaging log returns across assets: a portfolio's simple
  return is the weighted sum of its assets' simple returns; log returns add over time, not across assets.

### Follow-ups an interviewer asks next
- Which return do you average across stocks for a portfolio? (Simple returns: \(R_p = \sum_i w_i R_i\) exactly.)
- Daily signal, 5-day forward returns sampled every day: what changes? (Neighbouring targets share 4 of 5 days,
  so they are autocorrelated about 0.8 and the effective sample size is near \(n/5\).)
- A signal uses a data field released at 8:00 the next morning. Where does it go? (At its release time, not at
  the date it describes. Release dates and revisions are look-ahead traps too.)
