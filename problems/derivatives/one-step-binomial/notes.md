### The idea
With two possible outcomes and two traded assets (stock and bond), any payoff can be copied exactly. Two equations,
two unknowns: the number of shares and the cash. The option must cost what the copy costs, or there is an
arbitrage. The probability of an up move never appears in the equations, so it cannot appear in the price.

### Derivation
$$\Delta uS + Be^{r\,dt} = V_u,\quad \Delta dS + Be^{r\,dt} = V_d \;\Rightarrow\; \Delta = \frac{V_u - V_d}{(u-d)S},\quad
B = e^{-r\,dt}\frac{uV_d - dV_u}{u - d}.$$

Collecting terms, \(\Delta S + B = e^{-r\,dt}\,[qV_u + (1-q)V_d]\) with \(q = \dfrac{e^{r\,dt} - d}{u - d}\). Under \(q\) the stock's
expected growth is the bond's: \(quS + (1-q)dS = e^{r\,dt}S\). That is all "risk-neutral" means. If
\(e^{r\,dt} \ge u\), shorting the stock and lending beats the stock in both states (and the other way round if
\(e^{r\,dt} \le d\)): an arbitrage, and \(q\) falls outside \((0, 1)\).

Two steps: apply the same rule backwards node by node. For an American option compare, at each intermediate
node, the continuation value with the intrinsic value and keep the larger.

### Sanity checks
- \(u = 1.2\), \(d = 0.8\), \(r = 0\): \(q = \tfrac12\); the ATM call is worth half of 20, and \(\Delta = \tfrac12\).
- Call minus put equals \(S - Ke^{-r\,dt}\) in the one-step model too (parity is model-free).
- An American call on a non-dividend stock is never exercised early, so it equals the European call.

### Usual mistakes
- Using the real-world probability of an up move, or a "risk-adjusted" discount rate.
- Forgetting to discount the cash leg, or discounting with \(1 + r\,dt\) when \(r\) is continuously compounded.
- Checking exercise only at expiry for an American put; with a high rate the put is exercised early in the down
  state.

### Follow-ups an interviewer asks next
- *Three states and two assets?* The market is incomplete: \(q\) is not unique and no-arbitrage only gives a
  range of prices.
- *Why is the delta \((V_u - V_d)/((u-d)S)\) the same thing as the Black–Scholes delta?* It is the finite-difference
  slope of the option value in the stock price; as \(dt \to 0\) it becomes \(\partial V/\partial S\).
- *What happens to \(q\) as \(dt \to 0\) with \(u = e^{\sigma\sqrt{dt}}\)?* It tends to \(\tfrac12\), with a correction of
  order \(\sqrt{dt}\) that carries the drift \(r - \sigma^2/2\).
