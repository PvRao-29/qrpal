### The idea
Ask what the largest element does. Removing \(n\) from a permutation of \(n\) either deletes a fixed point (one fewer
cycle) or shortcuts it out of a longer cycle (same number of cycles), and there are \(n - 1\) places it could have
been. The same "1 way versus \(n - 1\) ways" split happens for records when you insert the largest value last or
elsewhere. So the two statistics share the Stirling numbers of the first kind, and both are sums of independent
indicators with probabilities \(1/i\).

### Derivation
**Distribution.** \(c(n, k) = c(n-1, k-1) + (n-1)c(n-1, k)\), \(c(0, 0) = 1\), and \(P(K = k) = c(n, k)/n!\). Equivalently
\(\sum_k c(n,k)x^k = x(x+1)\cdots(x+n-1)\), so \(K\) has the law of \(\sum_{i=1}^n I_i\) with independent \(I_i \sim \text{Bernoulli}(1/i)\).

**Records.** \(R_i\) = "position \(i\) holds the largest of the first \(i\) values": probability \(1/i\), and independent of the
relative order of the first \(i - 1\) values, hence of \(R_1, \dots, R_{i-1}\). Same law as \(K\).

**Moments.** \(E K = H_n = \sum 1/i \approx \ln n + 0.5772\), \(\mathrm{Var}\,K = \sum \frac1i(1 - \frac1i) = H_n - H_n^{(2)}\).

**Longest cycle.** The cycle through element 1 has length \(j\) with probability exactly \(1/n\) for each \(j = 1..n\)
(choose its other \(j - 1\) members in order: \(\frac{(n-1)!}{(n-j)!}\) ways, times \((n-j)!\) for the rest, over \(n!\)). Given
\(j\), the rest is a uniform permutation of \(n - j\) elements, so with \(q_n = P(\text{all cycles} \le m)\):

$$q_n = \frac1n\sum_{j=1}^{\min(m, n)} q_{n-j}, \qquad q_0 = 1.$$

If \(m \ge n/2\), at most one cycle can exceed \(m\), and a cycle of length \(L > n/2\) exists with probability \(1/L\):
\(q_n = 1 - \sum_{L=m+1}^{n} 1/L\). For \(n = 100\), \(m = 50\): \(1 - (H_{100} - H_{50}) \approx 0.312\), about \(1 - \ln 2\).

### Sanity checks
- A random permutation of a deck of 52 cards has on average \(H_{52} \approx 4.54\) cycles.
- \(P(K = 1) = 1/n\) (a single cycle) and \(P(K = n) = 1/n!\) (the identity).
- \(q_n\) with \(m = 1\) is \(1/n!\); with \(m = 2\) it is the number of involutions over \(n!\).

### Usual mistakes
- Computing \(c(n, k)/n!\) in floats: both overflow for \(n > 170\).
- A sliding-window sum for \(q_n\) that subtracts the outgoing term: when the \(q\)'s fall off quickly the subtraction
  wipes out every significant digit of a \(10^{-200}\) answer. Sum positive terms only.
- Thinking the cycle of element 1 is more likely to be short: its length is uniform.

### Follow-ups an interviewer asks next
- *Expected number of cycles of length exactly \(L\)?* \(1/L\) for \(L \le n\), by indicators over the possible cycles.
- *Expected length of the longest cycle?* About \(0.624n\) (the Golomb–Dickman constant).
- *Why does the 100-prisoner strategy beat \(2^{-100}\)?* Everyone succeeds or fails together: success is a single
  event about the permutation's cycles, not 100 independent coin flips.
