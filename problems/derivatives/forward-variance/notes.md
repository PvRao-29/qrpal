### The idea
In Black–Scholes with a time-dependent volatility \(\sigma(t)\), the price of an option expiring at \(T\) depends only on
the integrated variance \(\int_0^T\sigma(t)^2dt\), which is what the implied vol encodes: \(\sigma_T^2T = \int_0^T\sigma(t)^2dt\).
Differences of total variance are therefore variance over a future window, and a negative one would mean a
negative variance: impossible in any model, and an arbitrage in practice.

### Derivation
With \(w(T) = \sigma_T^2T\), the forward variance on \([T_1, T_2]\) is \(\dfrac{w(T_2) - w(T_1)}{T_2 - T_1}\). Piecewise-constant
instantaneous variance means \(w\) is piecewise linear, so
\(\sigma(t) = \sqrt{\big(w_{i-1} + v_i(t - T_{i-1})\big)/t}\) on \([T_{i-1}, T_i]\). Note that interpolating the *vol* linearly is
different, and can create a negative forward variance where the variance interpolation would not.

For the forward start: at \(T_a\) the option is a call struck at \(kS_{T_a}\), worth \(S_{T_a}\,\text{BS}(1, k, T_b - T_a, \sigma_{ab})\) by
homogeneity. Its only random part is \(S_{T_a}\), whose discounted expectation is \(Se^{-qT_a}\).

### Sanity checks
- Vols 20%, 22%, 21% at 3, 6 and 12 months: the forward vols are 20%, 23.8%, 19.9%. A small hump in implied vol is a
  big hump in forward vol, because the forward differences out the overlap.
- An inverted term structure (50%, 35%, 25%) is fine as long as \(\sigma^2T\) still rises: here 0.025, 0.061, 0.125.
- 30% at six months and 20% at a year: \(w\) falls from 0.045 to 0.04, an arbitrage.

### Usual mistakes
- Averaging vols, or interpolating vol linearly in time.
- Forgetting the first interval starts at 0, so the first forward vol equals the first implied vol.
- Pricing a forward start with the vol of \(T_b\) alone: it should see only the variance after \(T_a\).

### Follow-ups an interviewer asks next
- *What is the calendar arbitrage trade?* Sell the short-dated ATM-forward straddle, buy the long-dated one (in the
  right ratio); the long option is worth at least the short one at the same forward moneyness.
- *Does the condition hold strike by strike?* For each fixed forward moneyness \(K/F_T\), total variance must be
  non-decreasing in \(T\).
- *What is a cliquet?* A strip of forward-start options; its value depends on forward vols, not on spot vols, and
  is sensitive to how the smile moves, which this model ignores.
