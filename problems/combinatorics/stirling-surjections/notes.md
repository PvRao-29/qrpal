### The idea
Build the structure on \(\{1, \dots, n\}\) from one on \(\{1, \dots, n-1\}\) by deciding what the last element does: it
either starts something new on its own, or joins something that is already there. The number of ways to join is
what distinguishes the two kinds: \(k\) existing groups, or \(n - 1\) places to insert it into a cycle.

### Derivation
**Second kind.** Element \(n\) alone: \(S(n-1, k-1)\). Otherwise it joins one of the \(k\) groups of a partition of the rest:

$$S(n, k) = S(n-1, k-1) + k\,S(n-1, k).$$

**Onto maps.** A surjection is a partition into \(k\) groups plus a bijection from groups to boxes: \(k!\,S(n,k)\). Or by
inclusion-exclusion over the set of empty boxes: \(\sum_j (-1)^j\binom kj(k-j)^n\).

**First kind.** Element \(n\) is a fixed point: \(c(n-1, k-1)\). Otherwise insert it right after any of the \(n - 1\) other
elements in its cycle (writing each cycle as a sequence), which keeps the number of cycles:

$$c(n, k) = c(n-1, k-1) + (n-1)\,c(n-1, k), \qquad \sum_k c(n,k)x^k = x(x+1)\cdots(x+n-1).$$

**Bell.** \(B(n) = \sum_k S(n, k)\), or \(B(n+1) = \sum_j \binom nj B(j)\) (choose who shares a group with element \(n+1\)).

**Expected number of groups.** Count pairs (partition of \(\{1..n\}\), a marked group): \(\sum_k kS(n,k)\). Each such pair is
a partition of \(\{1..n+1\}\) in which \(n+1\) has joined the marked group; the partitions where \(n+1\) is alone are the
other \(B(n)\). So \(\sum_k kS(n,k) = B(n+1) - B(n)\) and

$$E[\text{groups}] = \frac{B(n+1)}{B(n)} - 1.$$

### Sanity checks
- \(S(n, 2) = 2^{n-1} - 1\); \(S(n, n-1) = \binom n2\); \(c(n, 1) = (n-1)!\); \(\sum_k c(n,k) = n!\).
- Bell numbers 1, 1, 2, 5, 15, 52, 203, 877, 4140, 21147, 115975.
- The expected number of groups is close to \(n/W(n) - 1\), where \(W\) is the Lambert function (so roughly \(n/\ln n\), approached slowly): 16.6 groups at \(n = 50\). A random partition has many small groups.

### Usual mistakes
- Using \((k-1)\) or \(n\) as the multiplier, or mixing the two recurrences up.
- Confusing labelled boxes (surjections) and unlabelled groups (Stirling): a factor \(k!\).
- Computing \(B(n+1)/B(n)\) in floats from huge integers: convert the exact ratio, not the two integers.
- Forgetting the \(n = k = 0\) convention, which every recurrence needs as its base.

### Follow-ups an interviewer asks next
- *Probability that \(n\) balls in \(k\) boxes leave none empty?* \(k!\,S(n,k)/k^n\).
- *Expected number of cycles of a random permutation?* \(H_n = 1 + \tfrac12 + \dots + \tfrac1n\) (see the cycles problem).
- *Partitions with no singleton group?* Inclusion-exclusion over the singletons, or the recurrence with the last element
  forced to join a group of size at least 1 already.
