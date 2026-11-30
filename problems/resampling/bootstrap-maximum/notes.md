### The idea
The bootstrap works when the statistic is a smooth function of the empirical distribution: then a resample
perturbs the statistic the way a new sample would. The maximum is not smooth, and it sits at the edge of the
support. A resample can never exceed the sample maximum, and it hits it exactly most of the time, so the
bootstrap distribution of \(\max - M^*\) has a lump of mass about 0.632 at zero, while the true distribution of
\(\theta - \max\) is continuous. No number of resamples fixes that.

### Derivation
**Atom.** \(M^* < \max\) iff all \(n\) draws miss the \(c\) top observations: \(P = (1 - c/n)^n\), so
\(P(M^* = \max) = 1 - (1 - c/n)^n \to 1 - e^{-c}\). Compute it as \(-\mathrm{expm1}\big(n\,\mathrm{log1p}(-c/n)\big)\).

**Exact law.** With \(F_k = \#\{x \le x_{(k)}\}/n\), \(P^*(M^* \le x_{(k)}) = F_k^{\,n}\). Difference to get the masses, and
compute moments of the gaps \(\max - x\) in two passes.

**m-out-of-n.** With \(m\) draws, \(P^*(M^*_m = \max) = 1 - (1 - 1/n)^m \approx m/n\). It is at most \(t\) iff
\(m \le \log(1 - t)/\log(1 - 1/n)\), about \(n\log\frac{1}{1-t}\): the atom vanishes when \(m/n \to 0\), and then the
bootstrap is consistent again (the price is choosing \(m\)).

**Coverage of the basic interval.** The atom above \(\alpha/2\) makes \(Q(1 - \alpha/2) = \max\), so the lower end is \(\max\)
itself. \(Q(\alpha/2) = x_{(n-j)}\) with \(j\) the largest integer such that \(((n-j)/n)^n \ge \alpha/2\). The interval covers
\(\theta\) iff \(2x_{(n)} - x_{(n-j)} \ge \theta\), that is iff

$$x_{(n)} - x_{(n-j)} \ \ge\ \theta - x_{(n)}:$$

the sum of the last \(j\) uniform spacings exceeds the final spacing. Uniform spacings are exchangeable, and
are independent exponentials divided by their total, so the event is \(\{G_j \ge E\}\) with \(G_j \sim \text{Gamma}(j)\)
and \(E \sim \text{Exp}(1)\) independent. \(P(E \le G_j) = 1 - E[e^{-G_j}] = 1 - 2^{-j}\). For large \(n\),
\(j = \lfloor -\log(\alpha/2) \rfloor\): 3 at \(\alpha = 0.05\), so the "95%" interval covers 87.5% of the time **for every
large \(n\)**.

### Sanity checks
- \(n = 1\): the bootstrap is a point, \(j = 0\), coverage 0.
- \(n = 10\), \(\alpha = 0.05\): \(0.7^{10} = 0.028 \ge 0.025 > 0.6^{10}\), so \(j = 3\) and the coverage is \(7/8\).
- The atom is already 0.651 at \(n = 10\) and 0.634 at \(n = 100\): the limit arrives fast.

### Usual mistakes
- `(1 - 1/n) ** n` for \(n = 10^{15}\): \(1 - 10^{-15}\) is stored with a relative error of about \(10^{-1}\) in its
  distance from 1, and the power multiplies it by \(n\).
- Forgetting ties at the top: \(c\) copies of the maximum give atom \(1 - (1 - c/n)^n\).
- Trusting the bootstrap standard error of the max as an error bar for \(\theta\): \(\max\) is biased low by about
  \(\theta/n\) for uniform data, and the bootstrap bias estimate only looks at the observed gaps.
- Computing coverage by simulation: the answer is a dyadic rational, and simulation never shows that.

### Follow-ups an interviewer asks next
- *What is a good interval for \(\theta\) here?* Use the pivot \(\max/\theta\), whose law is \(t^n\) on \([0, 1]\):
  \([\max,\ \max\,\alpha^{-1/n}]\) has exact coverage \(1 - \alpha\).
- *Which other statistics break the bootstrap?* Extremes and boundary parameters, the mean under infinite
  variance, non-smooth functions at a kink (\(|\bar x|\) at \(\mu = 0\)), and anything with dependence if you resample
  points.
- *How do you choose \(m\)?* Rules of thumb (\(m \propto n^{2/3}\) or \(\sqrt n\)), or by the stability of the answer
  across \(m\); subsampling (without replacement) is the safer cousin.
- *Is this relevant to returns?* Tail risk estimates (worst day, extreme quantiles) inherit the same problem;
  use extreme value theory or the m-out-of-n bootstrap.
