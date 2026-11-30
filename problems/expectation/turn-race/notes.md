### The idea
The game is memoryless: after a full round in which everybody misses, the situation is identical to the start.
So the winning probability satisfies a one-line equation in itself. No infinite series needs to be summed
(although the series is geometric and gives the same thing).

### Derivation
**Alternating.** Let \(x = P(\text{A wins})\). A wins on the first attempt with probability \(p\). Otherwise B
must miss, and then A faces the original game:

$$x = p + (1-p)(1-r)\,x \quad\Longrightarrow\quad x = \frac{p}{1-(1-p)(1-r)} = \frac{p}{p + r - pr}.$$

Equivalently, look at one round "A tries, then B tries if A missed". It ends with A winning with probability
\(p\), B winning with probability \((1-p)r\), or nothing. Whoever wins the first decisive round wins, so
\(x = \frac{p}{p + (1-p)r}\).

**Staggered: A, BB, AA, BB, ...** Write \(q = 1-p\), \(t = 1-r\). The start is not a restart point (A has only
one attempt there), so use the state "A is about to begin a block of two" with value \(y\):

$$y = (1-q^2) + q^2 t^2\, y \quad\Longrightarrow\quad y = \frac{1-q^2}{1-q^2t^2}.$$

From the start: A tries once, then B's block of two must fail, then A is at \(y\):

$$P(\text{A wins}) = p + q\,t^2\,\frac{1-q^2}{1-q^2t^2}.$$

### Sanity checks
- Fair coin: \(\tfrac{1/2}{3/4} = \tfrac23\). Fair die: \(\tfrac{6}{11}\). Going first is worth a lot when \(p\)
  is large and almost nothing when \(p\) is small (\(x \to \tfrac{p}{p+r}\) as \(p, r \to 0\)).
- Sum of 6 (\(p = \tfrac{5}{36}\)) against sum of 7 (\(r = \tfrac{6}{36}\)): \(\tfrac{30}{61} < \tfrac12\). Going
  first does not quite make up for the weaker target. With the staggered schedule A drops to
  \(\tfrac{10355}{22631} \approx 0.4576\).
- \(r = 1\): A wins only on the very first attempt, so both answers equal \(p\).

### Usual mistakes
- Answering \(p/(p+r)\): that ignores that B only gets to try when A has already missed.
- In the staggered game, writing the restart equation at the very start. The game never returns to "A has one
  attempt, then B two".
- Dividing 0 by 0 when \(p = r = 0\). Decide what the answer means before coding it.

### Follow-ups an interviewer asks next
- Which \(r\) makes the alternating game fair? (\(x = \tfrac12\) gives \(r = \frac{p}{1-p}\).)
- How much would you pay to go first for a 1 dollar prize with fair coins? (\(\tfrac23 - \tfrac13 = \tfrac13\).)
- Three players in rotation, each with probability \(p\)? (\(\frac{1}{1+q+q^2}\), then \(q\) and \(q^2\) times that.)
