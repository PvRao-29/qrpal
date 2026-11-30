### The idea
The American value needs, at each date, the continuation value \(E[\text{discounted future cash flow} \mid S_{t_j}]\).
A conditional expectation is the best predictor of a random variable given the state, which is exactly what a
least-squares regression estimates. So regress the realised future cash flows of the simulated paths on a few
functions of today's price, and use the fit as the continuation value. Working backwards, each path's cash flow is
always the one its *current* stopping rule would deliver.

### Derivation
At \(t_j\), for in-the-money paths, \(Y_i = CF_i\,e^{-r\,dt\,(\tau_i - j)}\) and \(\hat c(x) = \hat\beta_0 + \hat\beta_1x + \hat\beta_2x^2\) with
\(\hat\beta = (X^\top X)^{-1}X^\top Y\). Exercise when \(K - S > \hat c\). Two design choices matter:
- **In the money only.** Exercise is only ever considered there, and out-of-the-money paths would spend the fit's
  flexibility on a region that is irrelevant.
- **Realised cash flows, not fitted values.** The regression is only used to *decide*; the value carried backwards
  is what the path actually pays under the decisions. That keeps the estimator from compounding fitting error.

The in-sample average is biased high: the rule is tuned to the noise of the same paths. Applying a fixed rule to
fresh paths gives an achievable strategy, so its value is biased low. The truth lies between.

### Sanity checks
- The eight-path example gives 0.1144, against 0.0564 for the European put on the same paths.
- With \(K\) far above \(S_0\) the price is \(K - S_0\): immediate exercise.
- Scaling the regressor by \(K\) changes nothing in exact arithmetic (same span) but keeps \(X^\top X\) well
  conditioned; with raw prices near 100, \(S^2\) is \(10^4\) and the normal equations lose digits.

### Usual mistakes
- Regressing on all paths, or on the payoff at \(t_N\) instead of each path's current cash flow.
- Discounting the cash flow by one period instead of from its own payment date.
- Updating continuation values instead of cash flows (Tsitsiklis–Van Roy style), and then mixing the two.
- Forgetting that a path that exercises at \(t_j\) loses its later cash flow.

### Follow-ups an interviewer asks next
- *Which basis?* Low-order polynomials or Laguerre functions of the price, plus the European price as a regressor;
  more functions reduce bias but add variance, and the number of paths must grow with them.
- *How do you get an upper bound?* Andersen–Broadie duality: build a martingale from the regression and compute
  \(E[\max_j(\text{payoff}_j - M_j)]\).
- *Several assets?* Same algorithm, basis in several variables; that is the method's main advantage over trees and
  PDEs.
