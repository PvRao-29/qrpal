### The idea
A Beta prior times a binomial likelihood is another Beta: the exponents simply add. After that, every
question is a property of one distribution, Beta\((A, B)\) with \(A = a + k\) and \(B = b + n - k\).

### Derivation
$$\underbrace{p^{a-1}(1-p)^{b-1}}_{\text{prior}} \times \underbrace{p^{k}(1-p)^{n-k}}_{\text{likelihood}} = p^{A-1}(1-p)^{B-1}.$$

**Mean.** \(E[p \mid \text{data}] = \dfrac{A}{A + B} = \dfrac{a + k}{a + b + n}\), a weighted average of the prior
mean \(a/(a+b)\) and the observed frequency \(k/n\) with weights \(a + b\) and \(n\).

**Next \(m\) heads.** Given \(p\) the probability is \(p^m\), so average it over the posterior:

$$E[p^m \mid \text{data}] = \frac{B(A + m,\, B)}{B(A,\, B)} = \prod_{i=0}^{m-1} \frac{A + i}{A + B + i}.$$

The product is the chain rule: each head you see adds one to \(A\) before the next flip.

**Tail mass.** For integer \(A, B\), Beta\((A, B)\) is the law of the \(A\)-th smallest of \(N = A + B - 1\)
independent uniforms. That order statistic exceeds \(x\) exactly when at most \(A - 1\) of the uniforms fall
below \(x\):

$$P(p > x \mid \text{data}) = \sum_{j=0}^{A-1} \binom Nj x^j (1 - x)^{N-j}.$$

### Sanity checks
- Uniform prior, \(n\) heads in \(n\) flips: \((n+1)/(n+2)\), Laplace's rule of succession.
- Uniform prior, no data: \(m\) heads in a row has probability \(1/(m+1)\), not \(2^{-m}\). A coin of unknown bias
  produces streaks far more often than a fair one.
- After 3 heads in 3: the next two are both heads with probability \(\tfrac45 \cdot \tfrac56 = \tfrac23\), above
  \(0.8^2 = 0.64\), because \(E[p^2] \ge E[p]^2\).
- \(a + b\) acts as a number of flips already seen: Beta\((10, 10)\) plus three heads gives only \(13/23\).
- Uniform prior, 3 heads in 3: \(P(p > \tfrac12) = 1 - (\tfrac12)^4 = 15/16\).

### Usual mistakes
- Raising the posterior mean to the power \(m\). The flips are exchangeable, not independent.
- Returning the mode \((A-1)/(A+B-2)\) or the raw frequency \(k/n\) instead of the mean.
- Off by one in the binomial sum: \(A + B - 1\) trials, at most \(A - 1\) successes.

### Follow-ups an interviewer asks next
- *Posterior variance?* \(AB/\big((A+B)^2(A+B+1)\big)\), about \(\hat p(1-\hat p)/n\) once \(n\) is large.
- *Probability of \(j\) heads in the next \(m\) flips?* Beta-binomial:
  \(\binom mj B(A + j,\, B + m - j)/B(A, B)\).
- *Which prior if you know nothing?* Uniform, or Jeffreys' Beta\((\tfrac12, \tfrac12)\). Either is swamped
  once \(n \gg a + b\).
- *Tail mass when \(A, B\) are not integers?* The regularised incomplete beta function: a continued
  fraction or numerical integration.
