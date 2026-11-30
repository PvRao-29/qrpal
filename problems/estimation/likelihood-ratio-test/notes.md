### The idea
To test a restriction, fit the model twice, with and without it, and ask how much log-likelihood the restriction
costs. Wilks' theorem says that, when the restriction is true, twice that cost is approximately chi-squared with
one degree of freedom per parameter the restriction removes, whatever the model. So every likelihood ratio test
reduces to two fits and one tail probability.

### Derivation
**Poisson rates.** With \(c_i \sim \text{Poisson}(\lambda_i t_i)\), \(\log L = \sum_i (c_i\log(\lambda_i t_i) - \lambda_i t_i) + \text{const}\).
Free rates: \(\hat\lambda_i = c_i/t_i\). One rate: \(\hat\lambda = C/T\), giving expected counts \(e_i = t_iC/T\). Then

$$2\log\Lambda = 2\sum_i\Big[c_i\log\frac{c_i}{e_i} - (c_i - e_i)\Big], \qquad df = k - 1,$$

with \(0\log 0 = 0\). The bracket sums to zero but keeping it makes every term non-negative: each is
\(e_i\,h(u_i)\) with \(u_i = (c_i - e_i)/e_i\) and \(h(u) = (1+u)\log(1+u) - u \approx u^2/2\), which gives back Pearson's
\(\sum (c - e)^2/e\) for small deviations.

**Independence.** \(E_{ij} = R_iC_j/N\) maximises the likelihood under independence; \(G = 2\sum O\log(O/E)\) and
\(df = rc - 1 - (r - 1) - (c - 1) = (r-1)(c-1)\).

**The tail.** \(P(\chi^2_\nu \ge x) = Q(\nu/2, x/2)\), the regularised upper incomplete gamma function: series for
small \(x\), continued fraction for large \(x\), with the prefactor \(e^{-y}y^a/\Gamma(a)\) in logs. For integer \(\nu\)
there are closed forms: \(\nu = 2\): \(e^{-x/2}\); \(\nu = 1\): \(\operatorname{erfc}(\sqrt{x/2})\).

### Sanity checks
- 20 events against 10 in equal exposures: \(2\log\Lambda = 3.40\), \(p = 0.065\); Pearson gives \((5^2 + 5^2)/15 = 3.33\).
- \(\chi^2_1\) at 3.84 is 5%; \(\chi^2_2\) at 5.99 is 5%. The mean of \(\chi^2_\nu\) is \(\nu\), so a statistic near the
  degrees of freedom is unremarkable.
- A table with \(O_{ij} = R_iC_j/N\) exactly gives \(G = 0\), \(p = 1\).

### Usual mistakes
- Counting the degrees of freedom as the number of parameters of the big model rather than the number of
  constraints.
- Taking \(\log 0\) for empty cells (they contribute 0).
- Computing the tail as \(1 - P\) for large \(x\): a p-value of \(10^{-200}\) becomes 0.
- Trusting Wilks with tiny expected counts or with a parameter on the boundary (testing a variance component
  equal to zero gives a 50:50 mixture of \(\chi^2_0\) and \(\chi^2_1\), not \(\chi^2_1\)).

### Follow-ups an interviewer asks next
- *Wald, score and LR: how do they differ?* All three are asymptotically \(\chi^2\) and agree for large samples;
  Wald uses the curvature at the MLE, score at the null, LR both fits. LR is invariant to reparameterisation.
- *Why is Wilks true?* Expand the log-likelihood to second order around the MLE: \(2\log\Lambda \approx (\hat\theta - \theta_0)^\top I (\hat\theta - \theta_0)\),
  a sum of squared standard normals.
- *How would you test overdispersion against Poisson?* LR against a negative binomial; the null is on the
  boundary, so use the mixture distribution or a parametric bootstrap.
- *Where does this show up?* Comparing fill rates, error rates or event intensities across venues, strategies
  or regimes; and every nested-model comparison in a regression.
