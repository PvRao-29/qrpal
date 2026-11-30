### The idea
The relative rank of each arrival is independent of everything before it, and the best candidate overall is simply
the last leader. So all that matters at any moment is where you are, how many picks you have left, and whether you
hold the current leader. That is a small dynamic programme, and its optimal decisions turn out to be thresholds.

### Derivation
A leader at position \(m\) is the overall best with probability \(m/n\). After a leader at \(m\), the next leader is
at \(p > m\) with probability \(\frac{m}{p(p-1)}\) (no leader at \(m+1, \dots, p-1\) and one at \(p\)), and there is none
with probability \(m/n\).

Let \(R(m, j)\) be the chance of winning after a leader at \(m\) that you did **not** take, with \(j\) picks left, and
\(B(p, j)\) the value of facing a leader at \(p\) with \(j\) picks:

$$R(m, j) = m\sum_{p=m+1}^{n}\frac{B(p, j)}{p(p-1)}, \qquad
B(p, j) = \max\Big(\underbrace{\tfrac{p}{n} + R(p, j-1)}_{\text{accept}},\ \underbrace{R(p, j)}_{\text{pass}}\Big),$$

with \(R(\cdot, 0) = 0\) and answer \(B(1, k)\). Accepting is worth \(p/n\) (this leader is the best) plus whatever the
remaining picks can still do. Suffix sums make it \(O(nk)\).

For \(k = 1\) this is the classical problem: accept from \(t_1\), the first \(r\) with \(\sum_{i=r}^{n-1}\frac1i \le 1\),
so \(t_1 \approx n/e\) and the win probability tends to \(1/e\).

### Sanity checks
- \(n = 3\), \(k = 2\): \(5/6\); \(n = 100\): \(t = [38, 23]\) for one and two picks left.
- \(k = 2\), \(n \to \infty\): about \(0.5910 = e^{-1} + e^{-3/2}\), with thresholds near \(n/e\) and \(n e^{-3/2}\).
- \(k \ge n\): accept everyone, probability 1.

### Usual mistakes
- Using one threshold for every pick. With more picks left, start accepting earlier: a spare pick makes an early
  leader cheap to take.
- Forgetting that taking a leader still leaves later leaders to fight for: accepting is worth \(p/n + R(p, j-1)\), not
  \(p/n\).
- Comparing floats at the knife edge (\(n = 2\): accepting and passing both give \(1/2\)).

### Follow-ups an interviewer asks next
- *Minimise the expected rank instead?* A different payoff: the optimal rule accepts non-leaders too, and the
  expected rank stays bounded (about 3.87) as \(n \to \infty\).
- *Values instead of ranks?* With known value distributions the problem becomes a prophet-inequality problem; one
  threshold already gets half of the prophet's expected maximum.
- *Trading link?* Choosing when to execute among a stream of quotes, with a limited number of fills.
