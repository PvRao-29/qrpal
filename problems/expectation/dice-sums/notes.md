### The idea
The total of \(k + 1\) dice is the total of \(k\) dice plus one more independent die. Condition on that last
die and the bigger distribution comes from the smaller one: about \(n^2 s^2\) steps instead of \(s^n\) outcomes.

### Derivation
**Distribution.** Let \(p_k(t)\) be the probability that \(k\) dice total \(t\), with \(p_0(0) = 1\). Then

$$p_{k+1}(t) = \sum_{j=1}^{s} \frac1s\, p_k(t - j).$$

This is the **convolution** of two distributions: the distribution of a sum of independent pieces.

**Generating functions.** Pack one die into the polynomial \(g(x) = \tfrac1s (x + x^2 + \dots + x^s)\), whose
coefficient of \(x^j\) is \(P(\text{die} = j)\). Multiplying polynomials adds exponents and multiplies
coefficients, which is the convolution above. So \(P(n \text{ dice total } t)\) is the coefficient of \(x^t\) in
\(g(x)^n\), and the loop in the solution is polynomial multiplication written out.

**Mean and variance.** One die has \(E[X] = \frac{s+1}{2}\) and \(E[X^2] = \frac{(s+1)(2s+1)}{6}\), so
\(\mathrm{Var}(X) = E[X^2] - E[X]^2 = \frac{s^2 - 1}{12}\). Means always add. Variances add here because
\(\mathrm{Var}(X + Y) = \mathrm{Var}(X) + \mathrm{Var}(Y) + 2\,\mathrm{Cov}(X, Y)\) and independent dice have
covariance 0:

$$E[T] = \frac{n(s+1)}{2}, \qquad \mathrm{Var}(T) = \frac{n(s^2 - 1)}{12}.$$

**Tail.** \(P(T \ge t)\) is the sum of the entries from index \(t - n\) onwards.

### Sanity checks
- The list sums to 1 and is a palindrome: replacing every face \(x\) by \(s + 1 - x\) turns a total of \(t\)
  into \(n(s+1) - t\). That is why three d6 reach 11 or more exactly half the time.
- Two d6: mean 7, variance \(\tfrac{35}{6}\), standard deviation 2.42.
- Three d6 total 14 with probability \(\tfrac{15}{216}\) and five d6 with probability \(\tfrac{540}{7776}\).
  Both equal \(\tfrac{5}{72}\): a coincidence, and a good test of your code.
- The standard deviation grows like \(\sqrt n\) while the range grows like \(n\), so totals bunch around the
  mean. Ten d6: mean 35, standard deviation 5.4, \(P(T \ge 45) = 0.0390\) (normal approximation: 0.0393).

### Usual mistakes
- Using \(\tfrac{s^2}{12}\), the variance of a continuous uniform, for a die. A d6 has \(\tfrac{35}{12}\), not 3.
- Index slips: entry \(i\) of the list is the total \(n + i\), not \(i\).
- Returning \(P(T > t)\) instead of \(P(T \ge t)\).
- Counting unordered combinations. Three dice total 9 and 10 in six combinations each, but in 25 and 27
  ordered ways, so 10 is more likely.

### Follow-ups an interviewer asks next
- A closed form for the number of ways? (Inclusion-exclusion on dice that exceed \(s\):
  \(\sum_k (-1)^k \binom{n}{k} \binom{t - sk - 1}{n - 1}\).)
- Which total is most likely? (The middle one, \(\tfrac{n(s+1)}{2}\), or the two either side of it when that is
  not a whole number: 10 and 11 for three d6.)
- What if the second die always copies the first? (Same mean; the variance of the pair doubles to
  \(4\,\mathrm{Var}(X)\), because the covariance is no longer 0.)
