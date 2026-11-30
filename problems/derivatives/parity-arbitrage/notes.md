### The idea
A call minus a put with the same strike and expiry pays \(S_T - K\) in every state: it is a forward contract. A
forward can also be built from the stock and a bond, so the two must cost the same today. Nothing about volatility
or the distribution of \(S_T\) enters; that is why parity holds for every model, and why a violation is an
arbitrage rather than a disagreement about the model.

### Derivation
\(\max(S_T - K, 0) - \max(K - S_T, 0) = S_T - K\). The stock leg: \(e^{-qT}\) shares today, dividends reinvested,
become one share at \(T\). The cash leg: \(K\) zero-coupon bonds, worth \(K e^{-rT}\). Hence

$$C - P = S e^{-qT} - K e^{-rT} = e^{-rT}(F - K), \qquad F = S e^{(r-q)T}.$$

If \(C - P\) is larger (the call is rich): sell the call, buy the put, buy \(e^{-qT}\) shares, borrow \(K e^{-rT}\).
You collect the gap today and owe \(-(S_T - K) + S_T - K = 0\) at expiry (a *reversal* when you do it the other
way round, a *conversion* this way). With quotes, the sell-call direction collects
\(C_{bid} - P_{ask} - (S e^{-qT} - K e^{-rT})\) and the buy-call direction \(P_{bid} - C_{ask} + (S e^{-qT} - K e^{-rT})\).
Their sum is minus the two spreads, so at most one can be positive.

### Sanity checks
- With \(r = q = 0\): \(C - P = S - K\). An ATM call and put cost the same.
- With \(r > 0\) and no dividends an ATM call is worth more than the ATM put: \(C - P = S(1 - e^{-rT}) > 0\).
- The implied forward from a liquid ATM call and put is how desks read the market's forward (and from it the
  implied dividend or borrow rate) without trusting a dividend forecast.

### Usual mistakes
- Holding one share instead of \(e^{-qT}\) shares when the stock pays a yield.
- Discounting the strike with \(1/(1 + rT)\) when the rate is stated continuously compounded.
- Using mid prices for both legs: an apparent violation of a few cents is often inside the bid-ask band.
- Forgetting that parity is for **European** options; an American put can be worth more than parity says.

### Follow-ups an interviewer asks next
- *American options?* Only bounds: with no dividends, \(S - K \le C - P \le S - K e^{-rT}\).
- *What else breaks parity in practice?* Hard-to-borrow stock (shorting costs a fee, which acts like a dividend
  yield), early exercise, and dividends that differ from the forecast.
- *How do you read the borrow rate from options?* Solve the parity relation for \(q\): the implied yield, net of
  the known dividends, is the borrow fee.
