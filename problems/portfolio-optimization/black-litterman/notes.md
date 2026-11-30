### The idea
It is a textbook normal–normal Bayesian update. The prior on the vector of mean returns is centred on the
returns that would make the market portfolio optimal; the views are noisy linear observations of that vector.
The posterior mean is the prior mean plus a gain times the surprise \(Q - P\pi\), exactly like a Kalman filter
update, and everything that is correlated with a view portfolio moves with it.

### Derivation
**Reverse optimisation.** The unconstrained optimum of \(w^\top\mu - \tfrac\delta2 w^\top\Sigma w\) is
\(w = (\delta\Sigma)^{-1}\mu\); setting it to \(w_{\text{mkt}}\) gives \(\pi = \delta\Sigma w_{\text{mkt}}\).

**Update.** \(\mu \sim N(\pi, \tau\Sigma)\) and \(y = P\mu + \varepsilon\). Jointly normal, with
\(\operatorname{Cov}(\mu, y) = \tau\Sigma P^\top\) and \(\operatorname{Var}(y) = P\tau\Sigma P^\top + \Omega = A\).
Conditioning a normal vector:

$$\mu_{\text{BL}} = \pi + \tau\Sigma P^\top A^{-1}(Q - P\pi), \qquad M = \tau\Sigma - \tau\Sigma P^\top A^{-1}P\tau\Sigma .$$

By Woodbury this equals the precision form \(\big[(\tau\Sigma)^{-1} + P^\top\Omega^{-1}P\big]^{-1}\big[(\tau\Sigma)^{-1}\pi + P^\top\Omega^{-1}Q\big]\),
which needs \(\Omega^{-1}\); the update form does not, so it handles certain views.

**Tilts.** \((\delta\Sigma)^{-1}\mu_{\text{BL}} = w_{\text{mkt}} + \tfrac\tau\delta P^\top A^{-1}(Q - P\pi)\): the
\(\Sigma\) in the gain cancels against \(\Sigma^{-1}\), so the optimal portfolio is the market plus one position
in each view portfolio, \(\Lambda = \tfrac\tau\delta A^{-1}(Q - P\pi)\). A view that agrees with the prior
(\(Q = P\pi\)) produces no tilt at all.

### Sanity checks
- One asset, one absolute view: precision-weighted average,
  \(\mu = (\pi/\tau\sigma^2 + q/\omega)/(1/\tau\sigma^2 + 1/\omega)\) (0.125 in the example).
- \(\Omega \to \infty\) or \(\tau \to 0\): \(\mu_{\text{BL}} \to \pi\). \(\Omega = 0\): the views hold exactly.
- Rescaling a view (row of \(P\), entry of \(Q\), and \(\Omega\) consistently) changes nothing.
- The posterior covariance never exceeds the prior's: \(M \preceq \tau\Sigma\).

### Usual mistakes
- Computing \(\pi\) from historical means, or using \(\Sigma^{-1}\) instead of \(\Sigma\) in \(\pi = \delta\Sigma w\).
- Inverting \(\Omega\) (it can be zero or singular) or \(\Sigma\) when neither is needed.
- Expecting an asset outside every view to keep its prior return: it moves through \(\Sigma\).
- Forgetting that \(\tau\) and \(\Omega\) only matter through their ratio for the mean (scale both and the
  posterior mean is unchanged), but separately for the posterior covariance.

### Follow-ups an interviewer asks next
- *How do you choose \(\Omega\)?* Commonly \(\operatorname{diag}(P\tau\Sigma P^\top)\) (each view as uncertain as the
  prior on its portfolio), or from a confidence level per view (Idzorek's method).
- *Which covariance goes into the optimiser?* \(\Sigma + M\) (the predictive covariance of returns) is the
  Bayesian answer; with it the weights shrink towards cash by a factor of roughly \(1/(1+\tau)\).
- *What if the view is on a factor rather than on assets?* Then \(P\) is the factor-mimicking portfolio; the
  algebra is identical.
- *How is this related to ridge regression?* The posterior mean minimises a sum of two quadratic penalties:
  distance to \(\pi\) in the \((\tau\Sigma)^{-1}\) metric and distance of \(P\mu\) to \(Q\) in the \(\Omega^{-1}\) metric.
