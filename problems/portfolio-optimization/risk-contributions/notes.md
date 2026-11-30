### The idea
Volatility is homogeneous of degree one in the weights: double every position and the volatility doubles. For
such a function Euler's theorem says \(\sigma(w) = \sum_i w_i\,\partial\sigma/\partial w_i\), so "weight times
marginal risk" splits the total exactly, with nothing left over. Everything else is one derivative.

### Derivation
\(\nabla_w \sqrt{w^\top\Sigma w} = \Sigma w / \sigma\), so

$$\text{MRC}_i = \frac{(\Sigma w)_i}{\sigma}, \qquad \text{RC}_i = \frac{w_i(\Sigma w)_i}{\sigma}, \qquad
\text{PC}_i = \frac{w_i(\Sigma w)_i}{w^\top\Sigma w}.$$

Read \((\Sigma w)_i = \operatorname{Cov}(R_i, R_p)\): the component is \(w_i\operatorname{Cov}(R_i, R_p)/\sigma_p =
w_i \beta_{i,p}\sigma_p\), the asset's beta to the portfolio times its weight times the portfolio volatility, and
the percent is \(w_i\beta_{i,p}\). Since \(\sum_i w_i\beta_{i,p} = 1\), the percents add up to one.

The incremental risk is a finite difference, \(\sigma(w) - \sigma(w - w_i e_i)\). It equals the component only to
first order in \(w_i\): with \(v(t) = \sigma(w - t e_i)\), the incremental risk is
\(t\,\text{MRC}_i - \tfrac{t^2}{2}v''(\xi)\) at \(t = w_i\), and \(v'' \ge 0\) (volatility is convex), so for a
long position in a risky book the incremental risk is **below** the component.

### Sanity checks
- One asset: marginal \(\sigma\), component \(w\sigma\), percent 1.
- Uncorrelated assets: \(\text{PC}_i = w_i^2\sigma_i^2 / \sum_j w_j^2\sigma_j^2\). In the example 0.36 and 0.64.
- \(n\) symmetric assets at equal weights: every percent is \(1/n\), whatever the correlation.
- Scaling every weight by \(c > 0\) leaves marginals and percents unchanged and scales components by \(c\).

### Usual mistakes
- Dividing by the variance in the marginal (that is the derivative of the variance divided by \(2\sigma^2\), a
  different object) or forgetting the factor that makes the components add up.
- Reporting \(w_i^2\Sigma_{ii}/\sigma^2\), the "stand-alone" share, which ignores correlation and does not add up.
- Treating a negative percent as an error. A short that hedges the book has a negative contribution; the other
  positions then sum to more than 100%.
- Computing the incremental risk with the shortcut \(w^\top\Sigma w - 2w_i(\Sigma w)_i + w_i^2\Sigma_{ii}\): when
  what remains is a near-perfect hedge, that difference loses every significant digit.

### Follow-ups an interviewer asks next
- *You want each asset to carry the same risk. Can you solve for the weights?* That is risk parity: no closed
  form beyond two assets (or a diagonal \(\Sigma\), where \(w_i \propto 1/\sigma_i\)); a Newton or coordinate
  method on a convex reformulation.
- *How do you attribute risk to factors instead of assets?* With \(\Sigma = BFB^\top + D\), the factor
  exposures are \(x = B^\top w\), and the same Euler split applies to \((x, \text{specific})\).
- *Do the contributions tell you what to trade to cut risk fastest?* The marginal does: sell the asset with the
  largest marginal contribution per unit of weight (subject to the budget, compare marginals relative to each
  other).
- *Does Euler work for VaR or expected shortfall?* Yes, both are positively homogeneous; the contribution is the
  expected loss of the asset conditional on the portfolio being at (or beyond) its VaR.
