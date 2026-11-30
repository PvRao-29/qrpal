### The idea
At every decision you compare what you hold with what the rest of the game is worth if you give it up. The
"rest of the game" is a smaller copy of the same problem, so solve it backwards from the last roll. With no
last roll, the continuation is the game itself, and the value solves an equation in itself.

### Derivation
**Limited rolls.** Let \(f(k)\) be the value with \(k\) rolls left; \(f(1) = \frac{s+1}{2}\). Holding a face
\(x\) with \(k-1\) rolls still available, keep it iff \(x \ge f(k-1)\):

$$f(k) = \frac1s \sum_{x=1}^{s} \max\big(x,\ f(k-1)\big).$$

For a d6: \(f = \tfrac72, \tfrac{17}{4}, \tfrac{14}{3}, \tfrac{89}{18}, \tfrac{277}{54}, \dots\) The bar rises as
more rolls remain: keep 4+ with one re-roll left, 5+ with two, three or four left, only a 6 with five or more.

**Fee per re-roll.** Let \(V\) be the value just before a roll. After seeing \(x\), keeping pays \(x\) and
re-rolling pays \(V - c\):

$$V = \frac1s \sum_{x=1}^{s} \max(x,\ V - c).$$

So you keep \(x \ge a\) with \(a = V - c\), and subtracting \(a\) from both sides gives the clean condition
\(E[(X - a)^+] = c\): re-roll until the expected improvement from one more roll no longer covers the fee. In
practice try each threshold "keep \(x \ge k\)", whose value is

$$W_k = \frac{(k + \dots + s) - c\,(k-1)}{s-k+1}, \qquad V = \max_k W_k.$$

A d6 with \(c = 1\): \(a = 3\) since \(\tfrac16(1 + 2 + 3) = 1\), so \(V = 4\).

### Sanity checks
- \(f(k)\) increases to \(s\) but slowly: 30 rolls of a d6 are worth about 5.99.
- A d100 with a 1 dollar fee: keep 87 or better, \(V = \tfrac{1223}{14} \approx 87.36\). Roughly
  \(a \approx s - \sqrt{2cs}\).
- If \(c \ge \frac{s-1}{2}\) you never re-roll and \(V = \frac{s+1}{2}\).

### Usual mistakes
- Comparing every roll with the die's mean 3.5. That is only the right bar on the second-to-last roll.
- The classic trap for the fee game: "a re-roll costs 1 and is worth 3.5 on average, so
  \(X = 3.5(1-p) + (X-1)p\) and the best choice is never to re-roll, \(X = 3.5\)". The roll you *keep* does not
  average 3.5, because you only keep high faces. Keeping 3+ averages 4.5 and gives \(X = 4\). Even one re-roll
  after a 1 beats standing pat (2.5 against 1).

### Follow-ups an interviewer asks next
- You are paid the maximum of \(n\) rolls instead? (\(E[\max] = s - \sum_{j=1}^{s-1} (j/s)^n\); no decisions.)
- Fee game on a continuous \(U(0,1)\) draw? (\(\tfrac12(1-a)^2 = c\), so \(a = 1 - \sqrt{2c}\) and \(V = a + c\).)
- What if the fee is also charged on the first roll? (Subtract \(c\): \(V - c = a\).)
