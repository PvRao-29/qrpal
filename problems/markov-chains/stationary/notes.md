### The idea
\(\pi\) is a left eigenvector of \(P\) for eigenvalue 1. Finding it is linear algebra, not simulation: one
redundant equation is swapped for the normalisation. Return times are already encoded in \(\pi\); passage
times need a first-step system of their own.

### Derivation
**Stationary distribution.** \(\pi (P - I) = 0\). The rows of \(P\) sum to 1, so the columns of \(P - I\) add
up to the zero vector: the \(n\) balance equations are dependent, and for an irreducible chain exactly one is
redundant. Drop any one, add \(\sum_i \pi_i = 1\), and solve the \(n \times n\) system by elimination.

**Return time.** Returns to \(i\) cut the path into i.i.d. cycles of mean length \(m_i\), each containing one
visit to \(i\). The long-run fraction of time spent at \(i\) is therefore \(1/m_i\), and it is also \(\pi_i\):

$$m_i = \frac{1}{\pi_i} .$$

**First passage.** Make \(j\) absorbing. With \(h_j = 0\),

$$h_k = 1 + \sum_{l \ne j} P_{kl}\, h_l \quad (k \ne j), \qquad\text{i.e.}\qquad (I - Q)\,h = \mathbf{1},$$

where \(Q\) is \(P\) without row and column \(j\). One more step gives \(m_j = 1 + \sum_l P_{jl} h_l\), which must
agree with \(1/\pi_j\).

**Walk on a graph.** \(\pi_i = \deg(i) / 2|E|\), because \(\pi_i P_{ij} = 1/2|E| = \pi_j P_{ji}\) on every edge
(detailed balance).

### Sanity checks
- Two states with switch probabilities \(a\) and \(b\): \(\pi = (b, a)/(a + b)\), return to 0 in \((a+b)/b\) steps,
  passage \(0 \to 1\) in \(1/a\).
- Doubly stochastic \(P\) gives the uniform distribution.
- A knight in a corner has 2 moves out of a degree total of 336, so it returns after 168 moves on average.
  Reaching the opposite corner takes about 212.75.
- On an \(n\)-cycle, passage across \(d\) steps takes \(d(n - d)\): gambler's ruin again.

### Usual mistakes
- Solving \(P\pi = \pi\). The right eigenvector is the constant vector; \(\pi\) is the left one.
- Power iteration on a periodic or nearly reducible chain.
- Answering \(1/\pi_j\) for the passage from \(i\) to \(j\).

### Follow-ups an interviewer asks next
- When does \(P^k\) converge to \(\pi\)? (Irreducible and aperiodic; the rate is the second-largest eigenvalue modulus.)
- Expected visits to \(j\) between two visits to \(i\)? (\(\pi_j/\pi_i\).)
- When can you skip the solve? (Reversible chains: guess \(\pi\) from \(\pi_i P_{ij} = \pi_j P_{ji}\).)
- Commute time between two vertices of a graph? (\(2|E|\) times the effective resistance between them.)
