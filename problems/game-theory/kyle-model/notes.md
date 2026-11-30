### The idea
Two best responses meet. The market maker cannot tell informed from uninformed flow, so they move the price by a
fixed fraction \(\lambda\) of whatever arrives: the regression of \(v\) on \(y\). The insider, facing a linear price
impact, trades like a monopolist on a linear demand curve: aggressively enough to profit, cautiously enough not to
give the information away. With several auctions the insider spreads the trade out, and the market maker's job is
the same at each step with a smaller remaining variance.

### Derivation
**One auction.** Given \(\lambda\), the insider maximises \(E[(d - \lambda x - \lambda u)x \mid d] = (d - \lambda x)x\),
\(d = v - p_0\): \(x = d/(2\lambda)\), so \(\beta = 1/(2\lambda)\). Given \(\beta\), the market maker's
\(\lambda = \frac{\mathrm{Cov}(v, y)}{\mathrm{Var}(y)} = \frac{\beta\Sigma_0}{\beta^2\Sigma_0 + \sigma_u^2}\). Solving,

$$\beta = \frac{\sigma_u}{\sqrt{\Sigma_0}}, \qquad \lambda = \frac{\sqrt{\Sigma_0}}{2\sigma_u}, \qquad
\mathrm{Var}(v \mid y) = \frac{\Sigma_0}{2}, \qquad E[\pi] = \frac{\sigma_u\sqrt{\Sigma_0}}{2}.$$

The insider's order has variance \(\beta^2\Sigma_0 = \sigma_u^2\): exactly as much as the noise it hides behind.

**\(N\) auctions** (noise variance \(s^2 = \sigma_u^2/N\) each). Guess the insider's value after auction \(n\) is
\(\alpha_n d_n^2 + \delta_n\). Maximising \((d - \lambda x)x + \alpha_n\big[(d - \lambda x)^2 + \lambda^2 s^2\big]\):

$$\beta_n = \frac{1 - 2\alpha_n\lambda_n}{2\lambda_n(1 - \alpha_n\lambda_n)}, \quad
\alpha_{n-1} = \frac{1}{4\lambda_n(1 - \alpha_n\lambda_n)}, \quad \delta_{n-1} = \delta_n + \alpha_n\lambda_n^2 s^2,$$

and the market maker's regression gives \(\lambda_n = \beta_n\Sigma_n/s^2\), \(\Sigma_n = (1 - \beta_n\lambda_n)\Sigma_{n-1}\),
with \(\alpha_N = \delta_N = 0\). Going backwards from \(\Sigma_N\), \(\lambda_n\) is the root in \((0, \frac{1}{2\alpha_n})\) of
\(2s^2\lambda^2(1 - \alpha_n\lambda) = (1 - 2\alpha_n\lambda)\Sigma_n\). The boundary conditions sit at opposite ends
(\(\alpha_N = 0\) at the end, \(\Sigma_0\) at the start), so shoot: bisect on \(\Sigma_N\) until the backward pass returns
\(\Sigma_0\). (Equivalently, run a forward version and bisect on \(\alpha_0\).) Profit \(\alpha_0\Sigma_0 + \delta_0\).

### Sanity checks
- \(N = 1\) reproduces Part 1. \(\Sigma_0 = 4, \sigma_u^2 = 9\): profit 3; with two auctions 3.72; ten, 5.06.
- As \(N \to \infty\): profit \(\to \sigma_u\sqrt{\Sigma_0}\) (6 here), \(\lambda \to \sqrt{\Sigma_0}/\sigma_u\) except near the
  end, and \(\Sigma_n\) falls about linearly to 0: information enters the price at a constant rate and is fully
  revealed at the end.
- The market maker breaks even, so the insider's profit equals the noise traders' expected loss \(\sum_n\lambda_n s^2\).

### Usual mistakes
- Using \(\lambda = \beta\Sigma_0/(\beta^2\Sigma_0)\) (ignoring the noise in the denominator), or the insider's FOC
  without the impact of their own order on the price.
- In the dynamic problem, forgetting that today's trade worsens tomorrow's price (\(\alpha_n\) term) and getting the
  one-shot \(\beta = 1/(2\lambda)\) at every auction.
- Solving the cubic and taking the wrong root: only \(0 < \lambda_n < \frac{1}{2\alpha_n}\) satisfies the second-order
  condition with \(\beta_n > 0\).

### Follow-ups an interviewer asks next
- *Why does more noise raise the insider's profit?* More camouflage: \(\lambda\) falls and the insider scales up;
  the insider's profit is paid by the noise traders.
- *Several insiders?* They compete away profit and reveal information faster (Holden–Subrahmanyam).
- *Measuring \(\lambda\)?* Regress price changes on signed order flow: Kyle's lambda is the standard empirical
  price-impact measure, and its inverse is market depth.
