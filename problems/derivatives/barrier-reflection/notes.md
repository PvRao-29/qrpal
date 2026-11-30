### The idea
For a driftless Brownian motion, every path that touches the barrier and ends at \(x\) can be reflected after its
first touch into a path that ends at \(2b - x\). So the paths that end at \(x\) **and** touched \(b\) are counted by the
density at the mirror point. Subtract them and you have the density of paths that never touched. A drift only
adds an exponential weight (Girsanov), which shows up as the factor \(e^{2\nu b/\sigma^2}\) on the image.

### Derivation
With \(X_t = \ln(S_t/S) = \nu t + \sigma W_t\), \(\nu = r - q - \tfrac12\sigma^2\), \(b = \ln(B/S) < 0\):

$$p(x) = \frac{1}{\sigma\sqrt T}\Big[\varphi\Big(\frac{x - \nu T}{\sigma\sqrt T}\Big) - e^{2\nu b/\sigma^2}\varphi\Big(\frac{x - 2b - \nu T}{\sigma\sqrt T}\Big)\Big],\qquad x > b.$$

The knock-out is \(e^{-rT}\int_{\max(b, k)}^\infty(Se^x - K)p(x)\,dx\). The first term gives a vanilla-like piece; the image
term is the same integral with the spot replaced by \(B^2/S\), weighted by \((B/S)^{2\lambda - 2}\), \(\lambda = (r - q + \tfrac12\sigma^2)/\sigma^2\).
If \(B \le K\) the lower limit is the strike and the first piece is exactly the vanilla call; if \(B > K\) the lower
limit is the barrier and the payoff over \((b, k)\) is cut away too, which is why the formula changes. Knock-in by
parity: in plus out is vanilla, because exactly one of them is alive at expiry.

Touch probability: \(Q(\min \le b) = Q(X_T \le b) + e^{2\nu b/\sigma^2}Q(X_T > b \text{ for the image}) = \Phi\big(\tfrac{b - \nu T}{\sigma\sqrt T}\big) + e^{2\nu b/\sigma^2}\Phi\big(\tfrac{b + \nu T}{\sigma\sqrt T}\big)\).

### Sanity checks
- With zero log drift the touch probability is exactly twice the probability of ending below the barrier,
  \(2\Phi(b/\sigma\sqrt T)\): 60% for a barrier 10% away at 20% vol over a year. With \(r = q = 0\) the log drift is
  \(-\tfrac12\sigma^2\) and it rises to 63%.
- ATM call at 20% vol with the barrier at 90: 8.67 against the vanilla's 10.45. The knock-in is worth 1.79.
- As \(B \to S\) the knock-out goes to 0 linearly in \(S - B\); as \(B \to 0\) it becomes the vanilla.

### Usual mistakes
- Forgetting the drift factor on the image term, or using \(r\) instead of \(\nu\).
- Applying the \(B \le K\) formula when \(B > K\).
- Pricing a daily-monitored barrier with the continuous formula: discrete monitoring knocks out less often. A
  standard fix shifts the barrier away from spot by \(e^{\pm 0.5826\,\sigma\sqrt{\Delta t}}\) (Broadie–Glasserman–Kou).
- Simulating with a coarse time grid and checking the barrier only at grid points: the same bias.

### Follow-ups an interviewer asks next
- *Up-and-out call?* Same images with the barrier above; the payoff is capped by the barrier, so the price is small
  when \(K\) is close to \(B\), and delta can be negative near the barrier.
- *How do you hedge a down-and-out call when \(B \le K\) and \(r = q\)?* Statically: long the call, short
  \((K/B)\) puts struck at \(B^2/K\) (put-call symmetry), unwound when the barrier is hit.
- *What does a barrier do to vega?* It can flip its sign: more vol means more chance of being knocked out.
