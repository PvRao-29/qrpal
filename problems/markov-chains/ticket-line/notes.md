### The idea
Write \(+1\) for a $5 customer and \(-1\) for a $10 customer. The number of fives in the till is the running
sum, and the queue stalls exactly when the sum first reaches \(-1\). All \(\binom{n+m}{m}\) sign patterns are
equally likely, so this is a counting problem, and the reflection principle counts the bad patterns in one line.

### Derivation
Take a bad path, one that touches \(-1\), and flip every step after its **first** visit to \(-1\). The original
ends at \(n - m\); the flipped path ends at the mirror image \(-2 - (n - m)\), so it has \(n + 1\) down-steps
and \(m - 1\) up-steps. Conversely, when \(m \le n\) every path with those step counts ends below \(-1\), must
pass through it, and flips back to a bad path. The map is a bijection:

$$\#\text{bad} = \binom{n+m}{m-1}, \qquad P(\text{stall}) = \frac{\binom{n+m}{m-1}}{\binom{n+m}{m}} = \frac{m}{n+1},
\qquad P(\text{no stall}) = \frac{n + 1 - m}{n + 1} \quad (m \le n),$$

and 0 when \(m > n\).

**Ballot.** A must take the first ballot, probability \(a/(a+b)\). After that A leads by 1 and the remaining
\(a - 1\) votes for A and \(b\) for B must never bring the lead back to 0. That is a ticket line with \(n = a - 1\),
\(m = b\), probability \((a - b)/a\). Multiply:

$$P(\text{A strictly ahead throughout}) = \frac{a - b}{a + b} .$$

### Sanity checks
- \(n = m\): \(1/(n+1)\), the Catalan number \(C_n\) divided by \(\binom{2n}{n}\).
- \(m = 0\) gives 1 and \(m = n + 1\) gives 0.
- A one-vote win, \(a = b + 1\): \(1/(2b + 1)\). Leading all the way is rare in a close race.
- "Never behind" (ties allowed) is \((a - b + 1)/(a + 1)\), the ticket-line answer.

### Usual mistakes
- Mixing the weak and the strict version: the till may be empty, the count may not be level.
- Flipping the whole path, or flipping from the last visit instead of the first.
- Treating customers as independent coin flips with \(p = n/(n+m)\). The counts are fixed.
- Filling an \(n \times m\) table when the answer is one fraction.

### Follow-ups an interviewer asks next
- The cashier starts with \(c\) fives? (Bad paths now reach \(-(c+1)\): \(1 - \binom{n+m}{n+c+1} / \binom{n+m}{n}\).)
- A proof of the ballot result without reflection? (Cycle lemma: of the \(a + b\) rotations of any count,
  exactly \(a - b\) keep A strictly ahead.)
- The continuous version? (For Brownian motion, \(P(\max_{s \le t} W_s \ge x) = 2\,P(W_t \ge x)\).)
