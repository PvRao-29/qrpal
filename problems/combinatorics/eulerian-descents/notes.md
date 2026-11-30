### The idea
Insert the largest value \(n\) into a permutation of \(1..n-1\). Whether it creates a descent depends only on the gap
it goes into: at the very end, or between the two values of an existing descent, nothing changes; at the front or
inside an ascent, exactly one descent is added. Counting the two kinds of gaps gives the recursion.

### Derivation
A permutation of \(n - 1\) with \(j\) descents has \(j + 1\) "neutral" gaps (the end and its \(j\) descents) and \(n - 1 - j\)
"new descent" gaps (the front and its \(n - 2 - j\) ascents). So

$$A(n, k) = (k+1)A(n-1, k) + (n-k)A(n-1, k-1).$$

An explicit form: \(A(n,k) = \sum_{j=0}^{k}(-1)^j\binom{n+1}{j}(k+1-j)^n\).

**Moments.** Let \(I_i\) indicate a descent at \(i\): \(P = 1/2\). Adjacent pairs: \(P(I_i I_{i+1}) = P(\sigma_i > \sigma_{i+1} > \sigma_{i+2}) = 1/6\),
covariance \(-1/12\). Non-adjacent pairs involve disjoint positions and are independent. Hence

$$E D = \frac{n-1}{2}, \qquad \mathrm{Var}\,D = \frac{n-1}{4} - \frac{2(n-2)}{12} = \frac{n+1}{12} \quad (n \ge 2).$$

**Excedances.** Write \(\sigma\) in cycles, each starting with its largest element, cycles in increasing order of their
largest elements, and drop the brackets. The map is a bijection onto all words, and the word's descents sit exactly
where \(\sigma(i) < i\). Since \(\sigma(i) < i\) positions of \(\sigma^{-1}\) are the excedances of \(\sigma\), excedances have the Eulerian
distribution too.

### Sanity checks
- Rows: 1; 1 1; 1 4 1; 1 11 11 1; 1 26 66 26 1. Each row is symmetric (reverse the permutation) and sums to \(n!\).
- \(A(n, 1) = 2^n - n - 1\): choose the set of values before the single descent (not an initial segment).
- Worpitzky: \(x^n = \sum_k A(n,k)\binom{x+k}{n}\).
- The variance \((n+1)/12\) is far below the binomial \((n-1)/4\): neighbouring descents repel each other.

### Usual mistakes
- Treating the descent indicators as independent (variance \((n-1)/4\)).
- Off-by-one in the recursion: \((n - k)\), not \((n - k - 1)\), new-descent gaps when the result has \(k\) descents.
- Confusing descents (positions) with inversions (pairs).

### Follow-ups an interviewer asks next
- *Expected number of increasing runs in \(n\) random numbers?* \((n + 1)/2\): one more than the descents.
- *How are Eulerian numbers linked to sums of uniforms?* \(P(k \le U_1 + \dots + U_n < k + 1) = A(n,k)/n!\).
- *Expected length of the first increasing run?* \(\sum_{j \ge 1} P(\text{first } j \text{ increasing}) = \sum_{j=1}^{n} 1/j! \to e - 1\).
