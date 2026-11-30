### The idea
A path that breaks the rule has a first moment on the barrier. Reflect the part of the path before that moment in
the barrier line: you get a path that starts at the mirror image of the origin. The map is reversible (reflect
again before the first touch), so bad paths are exactly as many as unrestricted paths from the mirrored start.

### Derivation
Let \(n = a + b\), \(e = b - a\), and \(N(h) = \binom{n}{(n+h)/2}\), the number of \(\pm1\) walks of \(n\) steps from 0 to \(h\).

**One barrier at \(d = t\).** Bad walks touch \(t\). Reflecting before the first touch maps them onto all walks from
\(2t\) to \(e\), as many as walks from 0 to \(2t - e\). So

$$\#\text{good} = N(e) - N(2t - e) = \binom{a+b}{a} - \binom{a+b}{a+t} \quad (b - a < t).$$

In the grid: the mirror image of \((0,0)\) in \(y = x + t\) is \((-t, t)\), and \(\binom{a+b}{a+t}\) counts paths from there.

**Two barriers.** Subtracting the walks that touch \(t\) and those that touch \(-s\) removes walks that touch both twice;
add back those touching \(t\) then \(-s\), and \(-s\) then \(t\), and so on. Each term is a walk count from an iterated
mirror image; two reflections compose to a shift by \(2w\), \(w = s + t\):

$$\#\text{good} = \sum_{k \in \mathbb Z}\Big[N(e + 2kw) - N(2t - e + 2kw)\Big].$$

Only \(O(n/w)\) terms are non-zero. With factorials mod \(p\) precomputed, each term is \(O(1)\).

### Sanity checks
- \(a = b\), \(t = 1\): \(\binom{2n}{n} - \binom{2n}{n+1} = C_n\), the Catalan number.
- \(t\) larger than \(b\): the barrier is out of reach and the answer is \(\binom{a+b}{a}\).
- A band of width 3 around the diagonal (\(s = t = 2\)) with \(a = b = n\): each pair of steps leaves 0 and returns, two
  choices each: \(2^n\).
- The band count decreases to the single-barrier count as \(s \to \infty\).

### Usual mistakes
- Reflecting in the line one step too low (\(y = x + t - 1\)): that is the answer for "never cross" instead of "never
  touch". Decide which one the question means and check on a 2 x 2 grid.
- Two barriers with one subtraction each: paths that hit both are subtracted twice.
- Building \(\binom{n}{k}\) as exact integers at \(n = 2 \cdot 10^6\) in a loop: correct, very slow. Factorial tables mod \(p\).

### Follow-ups an interviewer asks next
- *Probability a symmetric random walk of \(2n\) steps never returns to 0?* \(\binom{2n}{n}/4^n\), by reflection again.
- *Probability that the maximum of a walk reaches level \(t\)?* \(P(S_n \ge t) + P(S_n > t)\): the reflection principle.
- *Paths that stay strictly below the diagonal except at the ends?* Force the first step right and apply the one-barrier
  formula from \((1, 0)\).
