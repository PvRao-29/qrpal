### The idea
Go through the complement, as for pairs. The difference is that "no day is used \(m\) times" still lets a day
be used \(1, 2, \dots, m-1\) times, so the complement is no longer a product over people. Count the allowed
assignments instead. An assignment is fixed by how many people each day gets and which people they are, and
that is exactly what multiplying one small polynomial per day keeps track of.

### Derivation
**The count.** Say day \(i\) gets \(k_i\) people, with \(k_1 + \dots + k_d = n\) and every \(k_i < m\). The
people can be dealt out in \(n!/(k_1! \cdots k_d!)\) ways, so the number of allowed assignments is

$$c_n = \sum_{\substack{k_1 + \dots + k_d = n \\ k_i < m}} \frac{n!}{k_1! \cdots k_d!} = n!\,[x^n]\,E(x)^d, \qquad E(x) = 1 + x + \frac{x^2}{2!} + \dots + \frac{x^{m-1}}{(m-1)!},$$

because expanding the \(d\) brackets picks one term \(x^{k_i}/k_i!\) from each. Then
\(P = 1 - c_n / d^n\). (Without the cap \(E\) is \(e^x\) and \(n!\,[x^n]\,e^{dx} = d^n\), every assignment.)

**One day at a time.** Let \(C_t(i)\) be the number of ways to put \(i\) labelled people into the first \(t\)
days. Choosing which \(j\) of them take day \(t\),

$$C_t(i) = \sum_{j=0}^{m-1} \binom{i}{j}\, C_{t-1}(i - j), \qquad C_0(0) = 1 .$$

That is \(d \times n \times m\) steps in exact integers, and the final row holds the answer for every \(i \le n\)
at once, which is what the follow-up needs.

**A shortcut.** \(Q = E^d\) satisfies \(E\,Q' = d\,E'\,Q\). Comparing coefficients gives a recurrence in the
number of people:

$$k\,c_k = \sum_{j=1}^{m-1} \binom{k}{j}\,\big((d+1)\,j - k\big)\,c_{k-j}, \qquad c_0 = 1 .$$

For \(m = 2\) it reads \(c_k = (d - k + 1)\,c_{k-1}\), the usual product. It costs \(n \times m\) steps.

**A quick estimate.** The number of people on one day is close to Poisson with mean \(\lambda = n/d\), and the
days are nearly independent, so

$$P \approx 1 - \Big(e^{-\lambda} \sum_{j < m} \frac{\lambda^j}{j!}\Big)^{d} .$$

For 88 people and triples this gives 0.510 against the exact 0.511. The cruder
\(1 - \exp\!\big(-\binom{n}{m} / d^{\,m-1}\big)\), from the expected number of \(m\)-sets that share a day, gives
0.561: it overshoots because such sets overlap (four people on a day are four triples).

### Sanity checks
- \(m = 2\) is the pair problem; \(n > d(m-1)\) gives 1; \(n < m\) gives 0; three people share a day with probability \(1/d^2\).
- With 365 days, even odds arrive at 23, 88, 187 and 313 people for \(m = 2, 3, 4, 5\).
- The threshold grows like \(d^{(m-1)/m}\): \(\sqrt d\) for pairs, \(d^{2/3}\) for triples.

### Usual mistakes
- Treating the occupancy patterns \((k_1, \dots, k_d)\) as equally likely. They carry multinomial weights.
- Doing it in floats without thought: \(d^n\) and \(n!\) overflow, and the shortcut's terms change sign once \(k > d + 1\).
- Presenting "each day is an independent binomial" as exact. The day counts add up to \(n\), so they are dependent.
- Follow-up: recomputing the whole table for every candidate \(n\).

### Follow-ups an interviewer asks next
- Expected number of days shared by at least \(m\) people? (\(d \cdot P(\text{Binomial}(n, 1/d) \ge m)\), by linearity; no independence needed.)
- Real birthdays are not uniform. Does that raise or lower the answer? (Raises it; uniform is the hardest case.)
- Probability that every day is somebody's birthday? (Same method with the bracket \(e^x - 1\): \(\sum_j (-1)^j \binom dj (1 - j/d)^n\).)
- Why is the Poisson estimate so good? (Giving each day an independent Poisson count and then conditioning on the total \(n\) reproduces the uniform assignment exactly.)
