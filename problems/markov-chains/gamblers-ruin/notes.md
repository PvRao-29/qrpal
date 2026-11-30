### The idea
A Markov chain on \(0..n\) with absorbing ends. Conditioning on the first step gives a second-order linear
recurrence with two boundary values. The same answers drop out of two martingales stopped at the exit time.

### Derivation
Let \(q = 1 - p\), \(r = q/p\) and \(w_i\) the win probability from \(i\). Then \(w_i = p\,w_{i+1} + q\,w_{i-1}\)
with \(w_0 = 0\), \(w_n = 1\). Rewrite it as \(w_{i+1} - w_i = r\,(w_i - w_{i-1})\): the increments are geometric, so

$$w_i = \frac{1 + r + \dots + r^{i-1}}{1 + r + \dots + r^{n-1}} = \frac{1 - r^i}{1 - r^n}, \qquad w_i = \frac{i}{n} \text{ when } p = \tfrac12 .$$

(Martingale version: \(r^{S_t}\) is a martingale, so \(r^i = w_i r^n + (1 - w_i)\).)

For the duration \(T\), \(S_t - (p - q)t\) is a martingale, so \(E[S_T] - (p - q)E[T] = i\) with
\(E[S_T] = n\,w_i\):

$$E[T] = \frac{n\,w_i - i}{p - q} \quad (p \ne \tfrac12), \qquad E[T] = i\,(n - i) \quad (p = \tfrac12,\ \text{from } S_t^2 - t).$$

**Near 1/2.** The duration formula is \(0/0\) at \(p = 1/2\) and nearly so next to it: \(n\,w_i\) and \(i\)
agree to many digits, and dividing by the tiny \(p - q\) magnifies what is left. Stable routes: solve the
tridiagonal first-step system \(D_i = 1 + p\,D_{i+1} + q\,D_{i-1}\) numerically; or run the difference recursion
\(e_k = r\,e_{k-1} - 1/p\) for \(e_k = D_{k+1} - D_k\) and fix \(e_0 = D_1\) from \(D_n = 0\); or expand the numerator
\(i(r^n - 1) - n(r^i - 1)\) in powers of \(\ln r\), where the first two orders cancel exactly. The win
probability is milder: the plain formula keeps about eight digits, and `expm1`/`log1p` restore the rest.

### Sanity checks
- With \(p > 1/2\), \(w_i\) must exceed \(i/n\). From the middle, \(w = 1/(1 + r^{n/2})\).
- A small edge compounds: \(p = 0.49\), \(i = 50\), \(n = 100\) gives \(w \approx 0.119\), not \(0.49\).
- Far from fair, the duration is about (distance to the likely barrier) / (drift per step).

### Usual mistakes
- Using the biased formulas at \(p = 1/2\), or trusting the duration formula a hair away from \(1/2\).
- Swapping \(q/p\) for \(p/q\).
- A sign error in the duration; it must be positive for both signs of \(p - q\).
- Forgetting \(i \in \{0, n\}\) and \(p \in \{0, 1\}\).

### Follow-ups an interviewer asks next
- An infinitely rich opponent (\(n \to \infty\))? (Ruin is certain if \(p \le 1/2\); otherwise you survive with
  probability \(1 - r^i\).)
- In an unfavourable game, small or large stakes? (Large: fewer steps for the drift to act on, which is bold play.)
- Variance of the fair duration from the centre of \([-a, a]\)? (\(\tfrac23 a^2 (a^2 - 1)\); the mean is \(a^2\).)
- The continuous version? (Brownian motion with drift: \(r^k\) becomes \(e^{-2\mu x/\sigma^2}\).)
