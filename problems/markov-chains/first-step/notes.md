### The idea
After one step the problem looks like itself again, possibly from a different state. Writing that down gives one
linear equation per state, and small problems collapse to one or two equations. The art is in choosing what to
call a state and in noticing which steps change nothing.

### Derivation
**A before B.** One state, "neither yet". The next round ends the game with A (probability \(a\)), ends it with B
(\(b\)), or leaves you where you were:

$$x = a + (1 - a - b)\,x \quad\Longrightarrow\quad x = \frac{a}{a + b} .$$

Empty rounds drop out: it is a race between two rates. A six before an odd number: \((1/6)/(4/6) = 1/4\).

**Both faces.** States: start, "seen only heads", "seen only tails". From "only heads" you wait for a tail,
\(E_H = 1 + p\,E_H\), so \(E_H = 1/q\); likewise \(E_T = 1/p\). Then

$$E = 1 + p\,E_H + q\,E_T = 1 + \frac{p}{q} + \frac{q}{p} .$$

**Crossing.** Let \(t_k\) be the expected time from \(k\) to \(k+1\). The wall gives \(t_0 = 1\). From \(k\), one
step; with probability \(q\) you drop to \(k - 1\), must climb back (\(t_{k-1}\)) and try again (\(t_k\)):

$$t_k = 1 + q\,(t_{k-1} + t_k) \quad\Longrightarrow\quad t_k = \frac{1 + q\,t_{k-1}}{p}, \qquad E = \sum_{k=0}^{n-1} t_k .$$

Fair walk: \(t_k = t_{k-1} + 2 = 2k + 1\), and the odd numbers add up to \(n^2\).

### Sanity checks
- \(b = 0\) gives 1; \(a = b\) gives \(1/2\) whatever the empty-round probability.
- Both faces: 3 for a fair coin (one toss, then a fair geometric wait of 2), and always at least 3.
- Crossing with \(p = 1\) is \(n\). Against the drift (\(p < 1/2\)), \(t_k\) grows like \((q/p)^k\); with the drift
  it settles near \(1/(p - q)\), so the total is about \(n/(p - q)\).
- The fair answer \(n^2\) is the diffusive scaling: \(n\) steps of a fair walk cover about \(\sqrt n\).

### Usual mistakes
- A before B: answering \(a\), or \(a/(1 - b)\). The empty rounds must be removed from both events.
- Both faces: \(1/p + 1/q\), as if you needed a head and then, separately, a tail.
- Crossing: forgetting the wall, or using the drift answer \(n/(p - q)\) when \(p \le 1/2\).

### Follow-ups an interviewer asks next
- Craps: probability of making a point of 4? (\(3/36\) against \(6/36\) for a seven: \(1/3\).)
- Expected tosses until both faces, given that the first toss was a head? (\(1 + 1/q\).)
- Variance of the fair crossing time? (Condition on the first step for the second moment; it grows like \(n^4\).)
- What if the wall at 0 is replaced by absorption? (Then it is gambler's ruin, and the walk may never reach \(n\).)
