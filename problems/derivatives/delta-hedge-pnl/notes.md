### The idea
A delta-hedged option has no exposure to the *direction* of the next move, only to its *size*. The short call is
short gamma: every move costs \(\tfrac12\Gamma(\Delta S)^2\), and in exchange the option's time decay (theta) pays you.
Black–Scholes sets the premium so that the two cancel when the stock moves with variance exactly \(\sigma^2\,dt\) per
step. The hedged P&L is therefore a running sum of "variance sold minus variance realised", weighted by dollar
gamma \(\tfrac12\Gamma S^2\) at the time and place of each move.

### Derivation
Self-financing account: \(V_{i+1} = V_ie^{r\Delta t} + \Delta_i(S_{i+1} - S_ie^{r\Delta t})\), so the hedge is worth
\(C_0e^{rT} + \sum_i\Delta_i(S_{i+1} - S_ie^{r\Delta t})e^{r(T - t_{i+1})}\) at \(T\). Over one step the short call plus hedge changes by
\(-\delta C + \Delta\,\delta S + r(C - \Delta S)\delta t\). Taylor: \(\delta C \approx \Theta\delta t + \Delta\delta S + \tfrac12\Gamma\delta S^2\); BS equation:
\(\Theta + rS\Delta + \tfrac12\sigma^2S^2\Gamma = rC\). Substituting,

$$\delta\Pi \approx \tfrac12\Gamma S^2\Big(\sigma^2\delta t - \big(\tfrac{\delta S}{S}\big)^2\Big).$$

Summed, the P&L is \(\approx \sum \tfrac12\Gamma_iS_i^2(\sigma^2 - \sigma_{realised,i}^2)\,\delta t\): path-dependent, since the same
realised variance costs more when it happens near the strike close to expiry (high gamma).

Hedging at the realised vol instead: the hedge then replicates the option priced at that vol, so the P&L tends to
\(C(\sigma_{price}) - C(\sigma_{real})\), grown to \(T\): deterministic, but locked in only if you knew the realised vol.

### Sanity checks
- A stock that never moves (with \(r = 0\)) gives back the whole premium: there was no variance to pay for.
- The estimate and the exact P&L differ by third-order terms and by the change of gamma within a step; they agree
  better as \(N\) grows, while the P&L itself has a spread of order \(1/\sqrt N\) around its mean.
- Selling at 20% on a stock that realises 45% loses roughly \(\tfrac12(0.45^2 - 0.2^2)\) times the average dollar gamma.

### Usual mistakes
- Forgetting interest on the cash account, or charging it on the premium only.
- Using the delta at the *new* price to compute the P&L of the step that led there (look-ahead).
- Reading the hedged P&L as "realised minus implied vol": it is variance, weighted by gamma along the path.
- Rebalancing at \(t_N\) as well: at expiry you settle, you do not hedge.

### Follow-ups an interviewer asks next
- *Which vol should you hedge at?* At implied: P&L is path-dependent but its mark-to-market is smooth. At
  realised: P&L is (in the limit) locked, but you don't know realised in advance.
- *How does the P&L scatter shrink with rebalancing?* Like \(1/\sqrt N\) (see the discrete hedging problem).
- *How do transaction costs change it?* Each rebalance costs half a spread times \(|\Delta_i - \Delta_{i-1}|\); rebalancing
  more often trades lower hedging error for higher cost (Leland's adjusted vol).
