### The idea
Everything is invariant under rotations: rotate \(x\) and \(\theta\) together and the estimator rotates with them,
so the risk depends only on \(\lVert\theta\rVert\). Stein's identity reduces the risk to a single expectation,
\(E[1/\lVert x\rVert^2]\), and \(\lVert x\rVert^2\) is a noncentral chi-square, which is a Poisson-weighted average
of central chi-squares whose reciprocal means are known exactly. The whole risk curve is one convergent series.

### Derivation
Take \(\sigma = 1\) (in general \(R(p, \lVert\theta\rVert, \sigma) = \sigma^2 R(p, \lVert\theta\rVert/\sigma, 1)\)),
\(c = p - 2\), \(S = \lVert x\rVert^2\), \(\lambda = \lVert\theta\rVert^2\).

**Stein.** For \(\hat\theta = x + g(x)\), \(E\lVert\hat\theta - \theta\rVert^2 = p + E[\lVert g\rVert^2 + 2\nabla\cdot g]\).
With \(g = -c\,x/S\): \(\lVert g\rVert^2 = c^2/S\) and \(\nabla\cdot g = -c(p-2)/S = -c^2/S\). So
\(R_{JS} = p - c^2\,E[1/S]\).

**Mixture.** \(S \mid K \sim \chi^2_{p+2K}\), \(K \sim \text{Poisson}(\lambda/2)\), and
\(E[1/\chi^2_\nu] = 1/(\nu - 2)\). Hence

$$R_{JS}(\lambda) = p - (p-2)^2 \sum_{k \ge 0} \frac{e^{-\lambda/2}(\lambda/2)^k}{k!}\cdot\frac{1}{p - 2 + 2k}.$$

Generate the weights from the mode \(k_0 = \lfloor\lambda/2\rfloor\) outwards by
\(w_{k+1} = w_k\,\frac{\lambda/2}{k+1}\), and normalise by their sum. An independent check:
\(E[1/S] = \int_0^\infty E[e^{-tS}]\,dt = \int_0^1 w^{p-3}e^{-\lambda(1 - w^2)/2}\,dw\). For \(p = 4\) that gives
\(E[1/S] = (1 - e^{-\lambda/2})/\lambda\).

**Positive part.** The estimators differ only on \(\{S < c\}\), where \(\hat\theta_{JS+} = 0\):

$$R_+ = R_{JS} + E\big[(\lambda - L_{JS})1\{S < c\}\big], \qquad \lambda - L_{JS} = -(1 - c/S)^2 S + 2(1 - c/S)\,x^\top\theta.$$

The identity \(E[x^\top\theta\,h(S)] = \lambda\,E[h(S')]\), \(S' \sim \chi^2_{p+2}(\lambda)\) (Stein's lemma
coordinate by coordinate, then the mixture with one more degree of freedom), gives
\(R_+ = R_{JS} - A + 2\lambda B\) with \(A = E_p[(S - 2c + c^2/S)1\{S<c\}]\) and
\(B = E_{p+2}[(1 - c/S)1\{S<c\}]\). Mix over \(K\) again; for central \(\chi^2_\nu\) with cdf \(P_\nu\),
\(E[S\,1\{S<c\}] = \nu P_{\nu+2}(c)\) and \(E[S^{-1}1\{S<c\}] = P_{\nu-2}(c)/(\nu-2)\). \(P_\nu(c)\) is the
regularised lower incomplete gamma \(P(\nu/2, c/2)\), from its series
\(\frac{x^a e^{-x}}{\Gamma(a+1)}\sum_n \frac{x^n}{(a+1)\cdots(a+n)}\). Since \(P_\nu(c)\) falls like
\((c/2)^{\nu/2}/\Gamma(\nu/2+1)\), only a few hundred terms matter.

### Sanity checks
- \(\theta = 0\): \(E[1/\chi^2_p] = 1/(p-2)\), so \(R_{JS} = p - (p - 2) = 2\) for every \(p\).
- \(\lambda \to \infty\): \(E[1/S] \approx 1/(\lambda + p - 2)\), so \(R \approx p - (p-2)^2/\lambda\). At
  \(p = 10\), \(\lVert\theta\rVert = 1000\): \(10 - 64\times 10^{-6}\).
- Positive part at \(\theta = 0\), \(p = 3\): \(2 - \big(3P_5(1) - 2P_3(1) + P_1(1)\big) \approx 1.6025\), with the odd
  chi-square cdfs written with erf.
- The risk increases with \(\lVert\theta\rVert\); the positive part is always below James–Stein, and they coincide
  when \(\lVert\theta\rVert\) is large (the event \(S < c\) becomes impossible).

### Usual mistakes
- Summing the Poisson series from \(k = 0\) with \(e^{-\lambda/2}\) as the first weight: zero for large \(\lambda\).
- Using \(\lambda = \lVert\theta\rVert\) instead of \(\lVert\theta\rVert^2/\sigma^2\), or forgetting the factor
  \(\sigma^2\) in front.
- Writing the noncentral weights as Poisson(\(\lambda\)) instead of Poisson(\(\lambda/2\)).
- In the positive part, forgetting the cross term \(2(1 - c/S)x^\top\theta\), which is the larger part of the gain
  away from \(\theta = 0\).
- Computing \(P_\nu\) from \(1 - Q\) for large \(\nu\): it is tiny and \(1 - Q\) loses all its digits.

### Follow-ups an interviewer asks next
- *What is the relative saving \(R/p\) for large \(p\)?* With \(\lVert\theta\rVert^2 = p\,a^2\),
  \(R/p \to a^2/(1 + a^2)\): exactly the Bayes risk of the best linear shrinker, learned from the data.
- *Is the positive-part estimator admissible?* No; it is dominated by smooth estimators, but only by a
  negligible margin.
- *Unknown \(\sigma^2\)?* Replace \(\sigma^2\) by \(\frac{\nu}{\nu+2}s^2\) for an independent \(s^2\) with \(\nu\)
  degrees of freedom; the risk formula gains a factor from \(E[s^2]\) and \(E[s^4]\).
- *How do you check the formula without trusting it?* Integrate the Laplace transform of \(S\), or simulate a few
  hundred thousand draws and compare within the standard error.
