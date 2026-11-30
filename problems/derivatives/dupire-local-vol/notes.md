### The idea
The density of \(S_T\) obeys the forward (Fokker–Planck) equation of the diffusion, and the density is
\(e^{rT}C_{KK}\) (Breeden–Litzenberger). Integrate the forward equation twice against \((S - K)^+\) and you get an equation
for the call surface itself, linear in \(\sigma_{loc}^2\). Every term in it is observable from prices, so you can solve for
\(\sigma_{loc}^2\) node by node.

### Derivation
With \(dS = (r - q)S\,dt + \sigma(S, t)S\,dW\), the transition density \(p\) satisfies
\(p_T = \tfrac12(\sigma^2K^2p)_{KK} - ((r - q)Kp)_K\). Differentiate \(C = e^{-rT}\int(s - K)^+p\,ds\) in \(T\), substitute, and integrate by
parts twice:

$$C_T = \tfrac12\sigma_{loc}^2(K, T)K^2C_{KK} - (r - q)KC_K - qC
\quad\Rightarrow\quad \sigma_{loc}^2 = \frac{C_T + (r - q)KC_K + qC}{\tfrac12K^2C_{KK}}.$$

The numerator is the price of a calendar spread adjusted for carry (it must be \(\ge 0\)), the denominator a butterfly
(it must be \(> 0\)): both are no-arbitrage conditions, which is why violating either leaves no real local vol.
On uneven grids use the quadratic-interpolation derivatives; their error is \(O(h^2)\) on an even grid, \(O(h)\) at
worst otherwise.

### Sanity checks
- Flat 25% surface: 0.2500 everywhere, to a few parts in \(10^4\) on a 2-wide strike grid.
- \(\sigma(t) = 0.2 + 0.1t\): the local vol depends on \(T\) only and equals \(\sigma(T)\), not the implied vol
  \(\sqrt{W(T)/T}\), which lags it.
- Displaced diffusion \(dS = \sigma(S + \alpha)dW\): local vol \(\sigma(K + \alpha)/K\), a downward skew. Its implied smile has about half
  that slope (the implied vol at \(K\) averages local vols between spot and \(K\)).

### Usual mistakes
- Dropping the carry terms, or using \(r\) where \(r - q\) belongs.
- Differentiating raw market quotes: errors of size \(\epsilon\) in prices become errors of order \(\epsilon/h^2\) in \(C_{KK}\), so a
  one-cent error with a one-dollar grid moves the local variance by a lot in the wings.
- One-sided differences in \(T\) at the edges, which silently drops accuracy to first order.

### Follow-ups an interviewer asks next
- *In implied-vol terms?* With total variance \(w(y, T)\), \(y = \ln(K/F)\):
  \(\sigma_{loc}^2 = w_T\big/\big[1 - \tfrac{y}{w}w_y + \tfrac14(-\tfrac14 - \tfrac1w + \tfrac{y^2}{w^2})w_y^2 + \tfrac12w_{yy}\big]\), much better behaved numerically.
- *What does local vol get wrong?* Its smile flattens as time passes (forward skew dies out), so it misprices
  forward-start and cliquet products, and its delta dynamics are opposite to what desks observe.
- *Why calibrate it at all?* It is the unique diffusion consistent with all vanillas, so it prices anything
  replicable by vanillas consistently, and it is the base for stochastic-local-vol models.
