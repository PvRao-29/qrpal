### The idea
Greeks are linear in positions, so hedging is solving a linear system. The stock is the only instrument with
delta and nothing else, so it goes last: first choose options to kill the second-order exposures (gamma and vega),
then wipe the leftover delta, including the delta those hedging options brought in, with shares.

### Derivation
With \(G_i, V_i, D_i\) the per-unit Greeks of the hedges and \(G_b, V_b, D_b\) the book's,

$$\begin{pmatrix}G_1 & G_2\\ V_1 & V_2\end{pmatrix}\begin{pmatrix}n_1\\ n_2\end{pmatrix} = -\begin{pmatrix}G_b\\ V_b\end{pmatrix},\qquad
\text{shares} = -(D_b + n_1D_1 + n_2D_2).$$

Under flat-vol Black–Scholes \(\text{vega} = \Gamma S^2\sigma T\), so the determinant is \(G_1G_2S^2\sigma(T_2 - T_1)\). Two
hedges with the same expiry are useless for separating gamma from vega: whatever kills one kills the other in a
fixed ratio. The cure is two expiries: short-dated options carry gamma per unit of vega, long-dated ones vega per
unit of gamma.

### Sanity checks
- Hedging a position with the identical option gives \(n = -\text{qty}\) and no shares: the book is flat.
- A short ATM call book is short gamma and short vega; the hedge buys a short-dated option for gamma and a
  long-dated one for vega, with opposite signs if the book's vega/gamma ratio lies outside the hedges' range.
- After the hedge the book is still exposed to theta, to the smile (strikes priced off the flat vol), and to
  second-order terms: vanna, volga, and gamma moving with spot.

### Usual mistakes
- Neutralising delta first, then adding options, and forgetting that they changed delta.
- Hedging vega with an option of the same expiry as the gamma hedge and getting a singular or wildly levered hedge.
- Mixing vega units (per vol point vs per unit) between book and hedges.

### Follow-ups an interviewer asks next
- *Why is a gamma-neutral book still risky?* Gamma changes with spot and time; it is a local hedge. And with a
  smile, vega is not one number: you need vega by strike and expiry (a vega grid).
- *What if the hedges are expensive to trade?* Minimise cost subject to tolerance bands on each Greek: a small
  linear or quadratic program instead of an exact solve.
- *Vega-neutral across expiries?* A flat-vol vega adds a 1-year and a 3-month vega one-for-one, which assumes the
  whole vol term structure moves in parallel; real books weight vega by expiry.
