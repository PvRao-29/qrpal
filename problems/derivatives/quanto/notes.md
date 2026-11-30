### The idea
To hedge a quanto you hold the foreign stock, whose domestic value is \(S\cdot X\). Your hedge gains when \(S\) rises, but
its domestic value also moves with \(X\), and if \(S\) and \(X\) are positively correlated, the moments when the stock is
high are the moments when your foreign holdings are worth more at home. The claim does not share that bonus,
so it is worth less: under the domestic measure the stock drifts lower by the covariance \(\rho\sigma_S\sigma_X\).

### Derivation
Under the foreign risk-neutral measure \(dS/S = (r_f - q)\,dt + \sigma_S\,dW_S\). The domestic measure has density
proportional to \(X_T e^{-(r_d - r_f)T}/X_0\) relative to the foreign one (the domestic money account in foreign
units is \(e^{r_dt}/X_t\)). Girsanov shifts every foreign Brownian motion by its covariance with \(\ln X\):
\(dW_S = d\tilde W_S - \rho\sigma_X\,dt\). So under the domestic measure

$$\frac{dS}{S} = (r_f - q - \rho\sigma_S\sigma_X)\,dt + \sigma_S\,d\tilde W_S,\qquad F_Q = Se^{(r_f - q - \rho\sigma_S\sigma_X)T},$$

and the quanto call is \(e^{-r_dT}[F_Q\Phi(d_1) - K\Phi(d_2)]\) with vol \(\sigma_S\): Black on the quanto forward, discounted
domestically. The composite call is on \(Y = SX\), a domestic asset paying yield \(q\), with variance
\(\sigma_S^2 + \sigma_X^2 + 2\rho\sigma_S\sigma_X\): plain Black–Scholes.

### Sanity checks
- \(\rho = 0\): no adjustment; the quanto forward is the foreign forward.
- \(\rho = 0.5\), \(\sigma_S = 20\%\), \(\sigma_X = 10\%\): the forward drops by 1% a year.
- If the stock tends to rise when its currency weakens against yours (\(\rho < 0\) in this convention), the quanto
  forward is **above** the foreign forward, and the quanto call is dearer than the same call with \(\rho = 0\).

### Usual mistakes
- The sign: it depends on how \(X\) is quoted. With \(X\) in domestic per foreign and \(\rho = \text{corr}(S, X)\) the
  adjustment is \(-\rho\sigma_S\sigma_X\); quote \(X\) the other way and the sign flips.
- Discounting at the foreign rate (the payoff is in domestic currency).
- Using the composite vol for a quanto: the quanto's payoff does not depend on \(X_T\) at all, so its vol is \(\sigma_S\).

### Follow-ups an interviewer asks next
- *How do you hedge a quanto?* Delta in the foreign stock, plus an FX position that changes as the stock's foreign
  value changes; the correlation shows up as the cost of rebalancing that FX hedge.
- *Is the correlation observable?* Only historically, or from quanto prices themselves; it is a real risk that
  desks carry and reserve against.
- *Where else does a covariance drift appear?* Any change of numeraire: forward measures in rates (convexity
  adjustments), and the asset-or-nothing digital (\(+\sigma^2\) drift under the stock measure).
