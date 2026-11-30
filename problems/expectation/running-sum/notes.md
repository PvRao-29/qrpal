### The idea
Condition on one roll. After a roll of \(j\) the problem is the same with the target moved \(j\) closer, so both
answers satisfy a linear recursion over the last \(s\) values. The only care needed is at the boundary.

### Derivation
**Rolls to reach \(n\).** Let \(E(m)\) be the expected rolls when \(m\) more points are needed; \(E(m) = 0\) for
\(m \le 0\). One roll is always made:

$$E(m) = 1 + \frac1s \sum_{j=1}^{s} E(m-j).$$

For \(m \le s+1\) this collapses to \(E(m) = (1 + \tfrac1s)^{m-1}\).

**Hitting \(x\).** Let \(h(m)\) be the probability the total is ever exactly \(m\); \(h(0) = 1\), \(h(m) = 0\)
for \(m < 0\). The total arrives at \(m\) from \(m-j\) by rolling \(j\), for exactly one \(j\):

$$h(m) = \frac1s \sum_{j=1}^{s} h(m-j).$$

**The limit, by renewal reasoning.** The number of integers in \(1..m\) that the total lands on is the number of
rolls made before passing \(m\). Each roll advances the total by \(E[\text{roll}] = \frac{s+1}{2}\) on average,
so about \(m / \frac{s+1}{2}\) of those \(m\) integers get hit: the long-run fraction, and hence the limit of
\(h\), is

$$h(m) \to \frac{1}{E[\text{roll}]} = \frac{2}{s+1} \quad \big(\tfrac27 \text{ for a d6}\big).$$

To make it exact, check that \(L(m) = \sum_{i=0}^{s-1} (s-i)\,h(m-i)\) does not change with \(m\). At \(m = 0\)
it equals \(s\); in the limit it equals \(h^* \cdot \tfrac{s(s+1)}{2}\). So \(h^* = \tfrac{2}{s+1}\).

### Sanity checks
- Wald: \(E[\text{total at stopping}] = \tfrac{s+1}{2} E(n)\), and the total overshoots \(n\) by \(\tfrac{s-1}{3}\) on
  average for large \(n\). So \(E(n) \approx \frac{2n}{s+1} + \frac{2(s-1)}{3(s+1)}\): for a d6,
  \(\tfrac{2n}{7} + \tfrac{10}{21}\), which gives 29.0476 at \(n = 100\).
- An \(n\)-sided die needs \((1 + \tfrac1n)^{n-1} \to e\) rolls to reach \(n\).
- \(h\) climbs \(\tfrac16, \tfrac{7}{36}, \dots\) up to \(x = 6\) (0.3602), drops at 7 (0.2536) because a single roll
  can no longer get there, then oscillates into \(\tfrac27 \approx 0.2857\).

### Usual mistakes
- Answering \(n / 3.5\), or rounding it up. The overshoot adds about half a roll.
- Boundary slips: \(E(m)\) must be 0 for every \(m \le 0\), and \(h(0) = 1\) while \(h(\text{negative}) = 0\).
- Guessing the limit is \(\tfrac16\) ("each face is equally likely") instead of one over the mean step.

### Follow-ups an interviewer asks next
- Probability the total hits \(x\) or \(x+1\), for large \(x\)? (The first total \(\ge x\) overshoots by \(k\) with
  probability \(\frac{s-k}{s(s+1)/2}\); \(k = 0\) or 1 gives \(\tfrac{11}{21}\) for a d6.)
- How would you get \(E(n)\) for \(n = 10^{12}\)? (Use the asymptote; the error decays geometrically. Or power
  the \(s \times s\) companion matrix.)
- What changes for a loaded die? (Weights \(p_j\) replace \(\tfrac1s\); the limit is still \(1/E[\text{roll}]\)
  provided the possible steps have greatest common divisor 1.)
