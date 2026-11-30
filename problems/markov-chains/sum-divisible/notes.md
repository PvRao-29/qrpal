### The idea
Only the residue of the sum modulo \(n\) matters, so the unbounded sum collapses to a Markov chain on \(n\)
states. The start sits on residue 0 without having arrived, which makes the question a **return time** to 0.

### Derivation
Let \(E_r\) be the expected further rolls from residue \(r \ne 0\) and put \(E_0 = 0\). One roll:

$$E_r = 1 + \frac1s \sum_{f=1}^{s} E_{(r+f) \bmod n}, \qquad r = 1, \dots, n-1 .$$

That is \(n - 1\) linear equations; solve them by elimination. From the start, one roll is forced:

$$E = 1 + \frac1s \sum_{f=1}^{s} E_{f \bmod n} .$$

**Why \(E = n\).** A roll moves the residue from \(r\) to \(t\) with probability \(c_{(t-r) \bmod n}/s\), where
\(c_d\) counts the faces congruent to \(d\). That depends only on \(t - r\), so every column of the transition
matrix sums to 1 as well as every row. A doubly stochastic chain has the uniform stationary distribution, face 1
makes the chain irreducible, and the mean return time to a state is \(1/\pi_0 = n\).

The same thing by hand: add the equation for \(E\) to the \(n - 1\) equations for the \(E_r\). On the right every
\(E_r\) appears with total weight 1, so \(E + \sum_r E_r = n + \sum_r E_r\).

### Sanity checks
- If \(n\) divides \(s\), every roll lands on each residue with probability \(1/n\): all \(E_r = n\).
- A one-sided die: \(E_r = n - r\) and \(E = n\).
- d6, \(n = 4\): \(E_1, E_2, E_3 = 98/25,\ 84/25,\ 86/25\), and
  \(1 + \tfrac16(2E_1 + 2E_2 + E_3) = 1 + \tfrac{450}{150} = 4\).

### Usual mistakes
- "Each roll hits a multiple with probability \(1/n\)". False in general: from residue 1 mod 4 only a 3 works.
- Treating the start as finished (answer 0), or keeping residue 0 as an unknown in the system.
- Forgetting faces that are multiples of \(n\): they leave the residue where it is.
- Returning \(n\) for the follow-up.

### Follow-ups an interviewer asks next
- A loaded die? (Still \(n\) while the residue chain is irreducible; the matrix stays doubly stochastic.)
- A die with only even faces and \(n\) even? (The sum lives on a subgroup of the residues; the answer is its
  size, \(n/\gcd(n, \text{faces})\).)
- Expected value of the sum when you stop? (Wald: \(E[\text{rolls}] \times E[\text{face}] = n(s+1)/2\).)
- The whole distribution of the number of rolls? (Make 0 absorbing; \(P(T > k)\) is the mass left after \(k\)
  steps, a power of the \((n-1) \times (n-1)\) block.)
