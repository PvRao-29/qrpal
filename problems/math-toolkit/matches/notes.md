### The idea
"No letter is in its own envelope" is the event that none of \(n\) overlapping events happens. That is what
inclusion-exclusion counts. Everything else reduces to it: exactly \(k\) matches means choosing the \(k\) lucky
letters and deranging the rest. The mean and variance need no distribution at all, only indicators.

### Derivation
**Inclusion-exclusion.** Let \(A_i\) be the set of assignments in which letter \(i\) is correct. Any \(j\)
specified letters are all correct in \((n-j)!\) assignments, and there are \(\binom{n}{j}\) ways to specify them:

$$D_n = \sum_{j=0}^{n} (-1)^j \binom{n}{j} (n-j)! = n! \sum_{j=0}^{n} \frac{(-1)^j}{j!}.$$

**Recursion.** Letter 1 goes into some envelope \(j \ne 1\): \(n - 1\) choices. Then either letter \(j\) goes into
envelope 1 (a swap, leaving \(D_{n-2}\)), or it does not (rename envelope 1 as "\(j\)'s forbidden envelope":
\(D_{n-1}\)):

$$D_n = (n-1)\,(D_{n-1} + D_{n-2}), \qquad D_0 = 1,\; D_1 = 0.$$

This gives 1, 0, 1, 2, 9, 44, 265, … in exact integers.

**Probabilities.**

$$P(\text{no match}) = \frac{D_n}{n!} = \sum_{j=0}^{n} \frac{(-1)^j}{j!} \to e^{-1}, \qquad
P(\text{exactly } k) = \frac{\binom{n}{k} D_{n-k}}{n!} = \frac{1}{k!}\sum_{j=0}^{n-k} \frac{(-1)^j}{j!}.$$

**Mean.** Let \(I_i = 1\) if letter \(i\) matches. \(E[I_i] = 1/n\), so \(E[M] = n \cdot \tfrac1n = 1\) for every
\(n\). Linearity does not care that the \(I_i\) are dependent.

**Variance.** For \(i \ne j\), \(E[I_i I_j] = \dfrac{1}{n(n-1)}\). So
\(E[M(M-1)] = \sum_{i \ne j} E[I_i I_j] = n(n-1)\cdot\dfrac{1}{n(n-1)} = 1\) when \(n \ge 2\), and

$$\operatorname{Var}(M) = E[M(M-1)] + E[M] - E[M]^2 = 1 + 1 - 1 = 1 \quad (n \ge 2).$$

For \(n = 1\) there are no pairs, \(M\) is always 1, and the variance is 0.

### Sanity checks
- The series is the Taylor series of \(e^{-1}\), cut off after \(n\) terms, and it alternates, so the error is
  below \(1/(n+1)!\). By \(n = 6\) the answer is 0.368 to three decimals: the number of letters hardly matters.
- Mean 1 and variance 1 match a Poisson(1) distribution, and indeed \(P(\text{exactly } k) \to e^{-1}/k!\).
- Exactly \(n - 1\) matches is impossible, so that probability is 0.

### Usual mistakes
- Treating the letters as independent: \((1 - 1/n)^n\). It has the same limit but is wrong for every finite \(n\).
- Returning \(1/e\). At \(n = 4\) the answer is 0.375.
- Forgetting the \(\binom{n}{k}\) in the exact-\(k\) count, or deranging \(n\) instead of \(n - k\) letters.
- Dropping the covariance terms in the variance: \(n \cdot \tfrac1n(1 - \tfrac1n) = 1 - \tfrac1n\) is not the answer.
  Each pair has covariance \(\tfrac{1}{n(n-1)} - \tfrac{1}{n^2} > 0\), and together the pairs add back exactly \(\tfrac1n\).

### Follow-ups an interviewer asks next
- Probability of at least one match with a full deck of 52? (\(1 - D_{52}/52! \approx 0.632\).)
- Why is the limit Poisson? (Many weakly dependent rare events with total mean 1.)
- Expected number of 2-cycles (pairs who hold each other's letters)? (\(\binom{n}{2}\cdot\dfrac{1}{n(n-1)} = \tfrac12\).)
- Each of \(n\) people draws a name from a hat for a gift exchange. Chance nobody draws their own? (Same problem: \(D_n/n!\).)
