### The idea
Three pieces. \(\pi\) comes from a linear solve, not from running the chain. \(d(n)\) can only go down, so "the first
\(n\) with \(d(n) \le \varepsilon\)" is a binary search. And \(P^n\) comes from repeated squaring, so each probe costs
\(O(m^3 \log n)\) instead of \(O(m^2 n)\). For reversible chains one number, the spectral gap, says how long it all
takes.

### Derivation
**Monotone.** \(\pi P = \pi\), so \(\mu_{n+1} - \pi = (\mu_n - \pi)P\). For any signed row vector \(v\),
\(\sum_j |\sum_i v_i P_{ij}| \le \sum_i |v_i| \sum_j P_{ij} = \sum_i |v_i|\): a step can blur a difference but never
sharpen it. Hence \(d(n+1) \le d(n)\).

**Search.** Square \(P\) until \(d(2^K) \le \varepsilon\). Then go down the bits: start at \(n = 0\) with
\(v = e_{\text{start}}\), and for \(k = K-1, \dots, 0\) move to \(n + 2^k\) (one product \(v P^{2^k}\)) if \(d\) is still
above \(\varepsilon\) there. The answer is the final \(n\) plus one. Cost: \(K\) squarings and \(K\) vector products.

**\(\pi\).** Replace one balance equation by \(\sum_i \pi_i = 1\) and eliminate. When a link is \(10^{-7}\), the GTH
variant (elimination that only adds and divides positive numbers) keeps every digit.

**Spectral gap.** The stationary vector takes eigenvalue 1, so the others sum to \(\operatorname{tr} P - 1\) and, for
3 states, multiply to \(\det P\): they are the roots of \(x^2 - (\operatorname{tr}P - 1)x + \det P\). Reversibility makes
\(D^{1/2} P D^{-1/2}\) (\(D = \operatorname{diag}\pi\)) symmetric, so they are real, and expanding \(\mu_n - \pi\) in its
eigenvectors gives \(d(n) \le \tfrac12 \sqrt{1/\pi_{\text{start}} - 1}\,(1 - \gamma^*)^n\). For the worst start,

$$\Big(\frac{1}{\gamma^*} - 1\Big)\ln\frac{1}{2\varepsilon} \;\le\; t_{\text{mix}}(\varepsilon) \;\le\; \frac{1}{\gamma^*}\ln\frac{1}{\varepsilon\,\pi_{\min}} .$$

### Sanity checks
- Two states from 0: \(d(n) = \frac{a}{a+b}|1 - a - b|^n\). For the example, \(\tfrac13 (0.7)^n\): 10 steps to reach 1%.
- Lazy \(m\)-cycle: \(\gamma = (1 - \cos(2\pi/m))/2 \approx \pi^2/m^2\), so mixing takes order \(m^2\) steps (for \(m = 20\),
  \(\gamma = 0.0245\) and 75 steps to reach \(\varepsilon = 0.1\)).
- Clusters: inside a group the chain sits on the bridge state a fraction \(1/c\) of the time and crosses with
  probability about \(\delta/c\), so \(\gamma \approx 2\delta/c^2\) and \(t \approx \frac{c^2}{2\delta}\ln\frac{1}{2\varepsilon}\):
  86,643 against the exact 86,648 for \(c = 5\), \(\delta = 10^{-4}\).

### Usual mistakes
- Dropping the \(\tfrac12\): total variation is half the \(\ell_1\) distance.
- Getting \(\pi\) as a row of \(P^N\) for a huge \(N\): slow chains are not there yet, and every squaring doubles the
  rounding error in the row sums.
- Stepping one step at a time: \(10^6\) steps of a 12-state chain is \(10^8\) multiplications.
- Taking the gap as \(1 - \lambda_2\) when \(\lambda_m\) is near \(-1\), which is a chain that oscillates.
- Reporting the spectral bound as the mixing time: it is only right up to a log factor.

### Follow-ups an interviewer asks next
- Why study lazy chains \((I + P)/2\)? (Eigenvalues \((1 + \lambda)/2 \ge 0\): no periodicity, for about twice the time.)
- Burn-in and effective sample size in MCMC? (Burn-in is about \(t_{\text{mix}}\); \(n\) correlated draws are worth
  about \(n\gamma/2\) independent ones for the slowest function.)
- A chain that is not reversible, like the drifting cycle? (Eigenvalues can be complex; the search still works,
  the gap bounds do not.)
