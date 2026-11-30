### The idea
Needing more than \(n\) draws means the first \(n\) draws sum to at most \(x\). For \(x \le 1\) that event is a
corner simplex of the unit cube with volume \(x^n/n!\), and adding up these tail probabilities produces the
exponential series.

### Derivation
Let \(S_n\) be the sum of \(n\) draws and \(N\) the number of draws needed. For \(0 \le x \le 1\), by induction,

$$P(S_n \le x) = \int_0^x P(S_{n-1} \le x - u)\,du = \int_0^x \frac{(x-u)^{n-1}}{(n-1)!}\,du = \frac{x^n}{n!},$$

$$E[N] = \sum_{n \ge 0} P(N > n) = \sum_{n \ge 0} \frac{x^n}{n!} = e^{x}.$$

Or condition on the first draw \(u\): if \(u > x\) you are done, otherwise the target becomes \(x - u\), so
\(f(x) = 1 + \int_0^x f(t)\,dt\), i.e. \(f' = f\) with \(f(0) = 1\).

**Past \(x = 1\).** The simplex \(\{u_i \ge 0,\ \sum u_i \le x\}\) still has volume \(x^n/n!\), but part of it
sticks out of the cube. The part with \(u_1 > 1\) is a simplex of size \(x - 1\) (substitute \(u_1 = 1 + v\));
remove it for each coordinate, add back the pairs removed twice, and so on:

$$P(S_n \le x) = \frac{1}{n!}\sum_{k=0}^{\lfloor x \rfloor} (-1)^k \binom{n}{k} (x-k)^n \qquad \text{(Irwin-Hall)}.$$

### Sanity checks
- \(x = 1\) gives \(e\). There, \(P(N = n) = \frac{n-1}{n!}\): \(\tfrac12\) for two draws, \(\tfrac13\) for three.
- Symmetry \(u \mapsto 1 - u\) gives \(F(x) = 1 - F(n - x)\) and \(F(n/2) = \tfrac12\); e.g. \(F_3(2) = 1 - \tfrac16\).
- \(n = 2\): \(x^2/2\) below 1 and \(1 - (2-x)^2/2\) above, hence 0.125 and 0.875.

### Usual mistakes
- Answering 2 because a draw averages \(\tfrac12\). By Wald, \(E[S_N] = E[N]/2\), but the sum *overshoots*: \(E[S_N] = e/2 \approx 1.36\), not 1.
- Returning \(e\) for every \(x\), or using \(x^n/n!\) beyond \(x = 1\) (it exceeds 1: \(2^3/3! = 4/3\)).
- Writing the integral equation with upper limit 1 instead of \(x\).
- Summing the alternating series in floats for large \(n\): the terms cancel catastrophically. Use the symmetry or exact rationals.

### Follow-ups an interviewer asks next
- Expected overshoot past 1? (\(e/2 - 1 \approx 0.359\), from Wald's identity.)
- Expected draws for \(1 < x \le 2\)? (Now \(f'(x) = f(x) - f(x-1)\), giving \(e^x - (x-1)e^{x-1}\).)
- And for large \(x\)? (Renewal theory: \(2x + \tfrac23\).)
- Draw uniforms until one is smaller than its predecessor. Expected draws? (Also \(e\): \(P(N > n) = 1/n!\).)
