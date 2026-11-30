### The idea
Start from any unbiased estimator, however silly, and average it over everything the data could have been given
the sufficient statistic. The result is still unbiased (tower property), its variance can only drop (the law of
total variance throws away the conditional part), and it is a function of the sufficient statistic only. When
the sufficient statistic is also complete, there is only one unbiased function of it, so you have found the best
unbiased estimator (Lehmann-Scheffé).

### Derivation
\(1\{X_1 = 0\}\) is unbiased for \(e^{-\lambda}\). \(T = \sum X_i\) is sufficient. Given \(T = t\), each of the \(t\)
events is equally likely to belong to any of the \(n\) observations (the Poisson process splits uniformly), so
\(X_1 \mid T = t \sim \text{Binomial}(t, 1/n)\) and

$$h(T) = P(X_1 = 0 \mid T) = \Big(1 - \frac1n\Big)^T, \qquad h_k(T) = \binom Tk\Big(\frac1n\Big)^k\Big(1 - \frac1n\Big)^{T-k}.$$

**Variances.** \(\mathrm{Var}(1\{X_1 = 0\}) = e^{-\lambda}(1 - e^{-\lambda})\). With \(T \sim \text{Poisson}(n\lambda)\) and the
generating function \(E[s^T] = e^{n\lambda(s - 1)}\) at \(s = (1 - 1/n)^2\):
\(E[h^2] = e^{-2\lambda + \lambda/n}\), so \(\mathrm{Var}(h) = e^{-2\lambda}(e^{\lambda/n} - 1)\).

**Bound.** \(I(\lambda) = 1/\lambda\) per observation; for \(g(\lambda) = e^{-\lambda}\) the Cramér-Rao bound is
\(g'(\lambda)^2/(nI) = \lambda e^{-2\lambda}/n\). Since \(e^x - 1 > x\), the UMVUE never attains it for finite \(n\), but
\(n\,\mathrm{Var}(h)/(\lambda e^{-2\lambda}) \to 1\).

### Sanity checks
- \(n = 1\): conditioning on \(T = X_1\) changes nothing, and \(h = 1\{X_1 = 0\}\).
- \(\lambda = 2\), \(n = 10\): variances 0.117, 0.00406 and 0.00366: Rao-Blackwell cuts the variance 29-fold and
  lands within 11% of the bound.
- The plug-in MLE \(e^{-\bar x}\) is biased (Jensen: \(E[e^{-\bar x}] = e^{-n\lambda(1 - e^{-1/n})} > e^{-\lambda}\)) but
  close to \(h\) for large \(n\): \((1 - 1/n)^T \approx e^{-T/n}\).

### Usual mistakes
- Plugging in \(\bar x\) and calling \(e^{-\bar x}\) unbiased.
- Conditioning on something that is not sufficient (the answer then depends on \(\lambda\) and is not a statistic).
- Writing \(1 - e^{-\lambda}\) and \(e^{\lambda/n} - 1\) as subtractions: at \(\lambda = 10^{-10}\) or \(n = 10^9\) they cancel to
  nothing. Use `expm1`.
- `math.comb(T, k) * p**k * q**(T - k)` with \(T = 10^6\): the coefficient overflows a double and the powers
  underflow. Sum logarithms instead.

### Follow-ups an interviewer asks next
- *Is there an unbiased estimator of \(1/\lambda\)?* No: \(E[h(T)] = \sum_t h(t)e^{-n\lambda}(n\lambda)^t/t!\) times
  \(e^{n\lambda}\) is a power series in \(\lambda\), which cannot equal \(e^{n\lambda}/\lambda\) at \(\lambda \to 0\).
- *What about \(e^{-2\lambda}\) from one observation?* The only unbiased estimator is \((-1)^{X}\), which is absurd
  (negative half of the time): unbiasedness is not always worth having.
- *Where does this matter?* Estimating the probability of no trades, defaults or fills in an interval from
  counts; and as the cleanest example of sufficiency, completeness and Lehmann-Scheffé.
- *Does conditioning help an estimator that is already a function of \(T\)?* No; it returns the same estimator.
