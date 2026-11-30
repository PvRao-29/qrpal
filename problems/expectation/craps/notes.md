### The idea
Condition on the first throw. If it sets a point, the rest of the game is a race between two sums, the point
and \(n+1\); every other throw is a "do-over" that changes nothing. In a race like that, the winner is decided by
the first decisive throw, so you only need the ratio of the two probabilities.

### Derivation
**Counting sums.** Of the \(n^2\) outcomes, the number with sum \(k\) is

$$w(k) = \min(k-1,\ 2n+1-k), \qquad 2 \le k \le 2n,$$

rising \(1, 2, \dots, n\) up to \(k = n+1\) and falling back to 1.

**Making a point \(k\).** Each throw wins with probability \(a = w(k)/n^2\), loses with probability
\(c = w(n+1)/n^2 = 1/n\), and otherwise repeats. Hence

$$P(\text{make } k) = a + (1-a-c)\,P(\text{make } k) \;\Longrightarrow\; P(\text{make } k) = \frac{a}{a+c} = \frac{w(k)}{w(k)+n}.$$

**Whole game.** Sum over first throws:

$$P(\text{win}) = \frac{w(n+1) + w(2n-1)}{n^2} + \sum_{k \text{ a point}} \frac{w(k)}{n^2}\cdot\frac{w(k)}{w(k)+n}.$$

For \(n = 6\): \(\frac{8}{36} + 2\Big(\frac{3}{36}\cdot\frac{3}{9} + \frac{4}{36}\cdot\frac{4}{10} + \frac{5}{36}\cdot\frac{5}{11}\Big) = \frac{244}{495}\).

### Sanity checks
- \(\frac{244}{495} \approx 0.4929\): the house edge on the pass line is \(\frac{7}{495} \approx 1.4\%\).
- The first throw wins \(\frac{8}{36}\), loses \(\frac{4}{36}\) and sets a point \(\frac{24}{36}\) of the time. The
  shooter is ahead until a point is set, then wins only \(\frac{67}{165} \approx 41\%\) of the time, because the
  losing sum \(n+1\) is the single most likely one.
- Small dice favour the shooter (\(n = 3, 4, 5\) give \(\frac59, \frac{15}{28}, \frac{461}{900}\)); from \(n = 6\) on
  the house wins, and as \(n \to \infty\) the probability falls to \(2\ln 2 - 1 \approx 0.386\).

### Usual mistakes
- Summing a geometric series for each point and losing track of a term. Use \(a/(a+c)\).
- Forgetting that the points come in mirror pairs with equal counts (4 and 10, 5 and 9, 6 and 8 for \(n = 6\)),
  or counting \(n+1\) or \(2n-1\) as a point.
- Using 7 and 11 literally for other \(n\): the special sums scale as \(n+1\) and \(2n-1\).

### Follow-ups an interviewer asks next
- Expected number of throws in a game with ordinary dice? (\(1 + \sum_k \frac{w(k)}{36}\cdot\frac{36}{w(k)+6} = \frac{557}{165} \approx 3.38\).)
- Probability the game ends on the first throw? (\(\frac{12}{36} = \frac13\) for \(n = 6\).)
- Why is the "don't pass" bet not simply favourable to the player? (Casinos make a first-throw 12 a push, which
  hands the edge back to the house.)
- Given that the shooter won, what is the chance it was on the first throw? (\(\frac{8/36}{244/495} = \frac{55}{122}\).)
