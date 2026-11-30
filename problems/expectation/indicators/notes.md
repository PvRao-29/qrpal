### The idea
Both questions ask for the expected value of a **count**. Don't look for the distribution of the count: write it
as a sum of 0/1 indicators and add up their probabilities. Linearity of expectation holds even when the
indicators depend on each other, which they do here.

### Derivation
**Loops.** Suppose \(k\) strands are left, so \(2k\) loose ends and \(\binom{2k}{2} = k(2k-1)\) equally likely
pairs. Exactly \(k\) of those pairs are the two ends of one strand, so

$$P(\text{this tie closes a loop}) = \frac{k}{k(2k-1)} = \frac{1}{2k-1}.$$

Either way the number of strands drops by one (a strand becomes a loop, or two strands merge into one). So the
ties happen with \(k = n, n-1, \dots, 1\) strands, and with \(I_k\) the indicator that the tie at \(k\) strands
closes a loop,

$$E[\text{loops}] = \sum_{k=1}^{n} E[I_k] = \sum_{k=1}^{n} \frac{1}{2k-1} = 1 + \frac13 + \frac15 + \dots + \frac{1}{2n-1}.$$

**Mixed neighbours.** Let \(N = b + g\) and let \(J_i\) indicate that positions \(i\) and \(i+1\) hold one boy
and one girl. By symmetry every slot looks like the first two positions:

$$P(J_i = 1) = \frac{b}{N}\cdot\frac{g}{N-1} + \frac{g}{N}\cdot\frac{b}{N-1} = \frac{2bg}{N(N-1)},
\qquad E\Big[\sum_{i=1}^{N-1} J_i\Big] = \frac{2bg}{b+g}.$$

### Sanity checks
- \(n = 1\): one loop. \(n = 2\): \(1 + \tfrac13\). The last tie (\(k = 1\)) always closes a loop.
- Growth: \(\sum_{k \le n} \frac{1}{2k-1} = H_{2n} - \tfrac12 H_n \approx \tfrac12 \ln n + 0.98\). A hundred noodles
  give about 3.28 loops; a million give under 8.
- The line: \(b = g = 10\) gives exactly 10. The answer is the harmonic mean of \(b\) and \(g\); with \(g = 0\) it is
  0, and with one girl among many boys it tends to 2 (she has two neighbours unless she is at an end).

### Usual mistakes
- Using \(1/k\) or \(1/(2k)\) for the loop probability: count pairs of *ends*, not strands.
- Treating neighbours as independent coin flips, which gives \(2bg(N-1)/N^2\) (9.5 instead of 10): the line is
  drawn without replacement.
- Worrying that the indicators are dependent. They are, and it does not matter for the mean.

### Follow-ups an interviewer asks next
- Probability of ending with one single loop? (Never close early: \(\prod_{k=2}^{n} \frac{2k-2}{2k-1}\).)
- Variance of the number of loops? (The \(I_k\) are in fact independent, so it is \(\sum p_k(1-p_k)\).)
- Expected number of boy-boy adjacent pairs? (\((N-1)\frac{b(b-1)}{N(N-1)} = \frac{b(b-1)}{b+g}\).)
- Same line bent into a circle? (\(N\) slots instead of \(N-1\): \(\frac{2bg}{N-1}\).)
