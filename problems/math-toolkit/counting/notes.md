### The idea
Count ordered things first, because ordered counts are plain products, then divide by the number of orders you
did not mean to distinguish. Everything here is that one move.

### Derivation
**Choosing.** Picking \(k\) of \(n\) items *in order* can be done in \(n(n-1)\cdots(n-k+1)\) ways. Each
unordered set was counted once per ordering of its members, \(k!\) times:

$$\binom{n}{k} = \frac{n(n-1)\cdots(n-k+1)}{k!} = \frac{n!}{k!\,(n-k)!}.$$

To compute it, grow the answer one factor at a time. With \(m = n - k\),

$$\binom{m+i}{i} = \binom{m+i-1}{i-1}\cdot\frac{m+i}{i}, \qquad i = 1, \dots, k.$$

Every intermediate value is itself a binomial coefficient, so multiplying first and then dividing by \(i\) is
exact in integers. Replace \(k\) by \(\min(k, n-k)\) first: the loop then has at most \(n/2\) steps, and
\(\binom{10^{12}}{10^{12}-3}\) takes three.

**Arranging.** If all \(N = \sum_i c_i\) letters were different there would be \(N!\) orderings. Permuting the
\(c_i\) identical copies of letter \(i\) among themselves changes nothing, so divide by each \(c_i!\):

$$\frac{N!}{c_1!\,c_2!\cdots c_r!} = \binom{c_1}{c_1}\binom{c_1+c_2}{c_2}\binom{c_1+c_2+c_3}{c_3}\cdots$$

The product form (choose the positions of one letter at a time) reuses `choose` and never forms a factorial.

**Sums (stars and bars).** Write `total` as a row of stars and cut it into `parts` groups with `parts − 1` bars.
Every arrangement of stars and bars is one solution with non-negative parts, so there are

$$\binom{\text{total} + \text{parts} - 1}{\text{parts} - 1}.$$

For positive parts, give each part one star first and distribute the remaining \(\text{total} - \text{parts}\)
freely: \(\binom{\text{total} - 1}{\text{parts} - 1}\).

### Sanity checks
- \(\binom{52}{5} = 2{,}598{,}960\), and \(\binom{n}{2} = n(n-1)/2\) is the number of pairs.
- MISSISSIPPI: \(11! / (4!\,4!\,2!) = 34{,}650\).
- \(\sum_k \binom{n}{k} = 2^n\): every subset is counted once.
- Ten as three positive parts: two cuts among the nine gaps between ten stars, \(\binom{9}{2} = 36\).

### Usual mistakes
- Computing \(n!/(k!(n-k)!)\) directly: impossible for large \(n\), and slow well before that.
- Using float division. \(\binom{100}{50}\) has 30 digits; a float keeps 16.
- Dividing before multiplying (`c // i * (m + i)`), which is not exact.
- Mixing up ordered and unordered sums. Stars and bars counts **ordered** sums (compositions). Unordered sums
  (partitions) have no simple formula.

### Follow-ups an interviewer asks next
- Probability of exactly one pair in five cards? (\(13\binom{4}{2}\binom{12}{3}4^3 / \binom{52}{5} \approx 0.4226\).)
- Lattice paths from \((0,0)\) to \((a,b)\) using right and up steps? (\(\binom{a+b}{a}\): choose which steps go right.)
- Why is \(\binom{n}{k} = \binom{n-1}{k-1} + \binom{n-1}{k}\)? (Either the last item is in the set or it is not.)
- How many non-negative solutions of \(x_1 + \dots + x_r \le n\)? (Add a slack variable: \(\binom{n+r}{r}\).)
