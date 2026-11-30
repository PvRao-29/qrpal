### The idea
Condition on the first bet. Bold play sends the fortune \(x\) to \(2x\) (below \(1/2\), unless you lose everything)
or to \(2x - 1\) (above \(1/2\), unless you win outright). Doubling shifts the binary expansion of \(x\) by one
place, so the success probability is read off the digits of \(x\), one bet per digit. A fortune like \(k/n\) has
digits that eventually repeat: the fortune cycles, and one linear equation closes the cycle.

### Derivation
With \(q = 1 - p\), \(f(0) = 0\) and \(f(1) = 1\):

$$f(x) = p\,f(2x) \quad (x \le \tfrac12), \qquad f(x) = p + q\,f(2x - 1) \quad (x \ge \tfrac12).$$

Write \(x = 0.b_1 b_2 b_3\ldots\) in binary. A 0-digit multiplies everything after it by \(p\); a 1-digit adds
\(p\) (win now) and multiplies the rest by \(q\). Unrolled:

$$f(x) = \sum_{j \,:\, b_j = 1} p \prod_{i < j} c_i, \qquad c_i = \begin{cases} p & b_i = 0 \\ q & b_i = 1 \end{cases}$$

So \(3/4 = 0.11_2\) gives \(p + qp\) and \(5/8 = 0.101_2\) gives \(p + qp^2\). For \(x = k/2^m\) the sum stops after
\(m\) digits.

**Any fortune.** In units, \(f(j) = c_j + d_j\,f(j')\) with \(j' = 2j\) or \(2j - n\). There are only \(n\) fortunes, so
the sequence \(j_0, j_1, \dots\) either reaches the goal or revisits a fortune. Around a cycle,
\(f(j_\mu) = A + B\,f(j_\mu)\), so \(f(j_\mu) = A/(1 - B)\), where \(B\) is the product of the \(d\)'s. A cycle needs a
step of each kind, so \(B \le pq \le \tfrac14\). Then step back through the fortunes before the cycle. Example:
\(1/3 = 0.0101\ldots_2\) gives \(f(1/3) = p\,f(2/3)\) and \(f(2/3) = p + q\,f(1/3)\), so \(f(1/3) = p^2/(1 - pq)\).
This is \(O(\text{orbit length}) \le O(n)\) work, against \(O(n^3)\) for the full system.

**Why bold play wins.** Every bet of size \(s\) changes your expected fortune by \(-(q - p)s\). If you stop only at 0
or at the goal, optional stopping gives

$$P(\text{success}) = x - (q - p)\,E[\text{total amount staked}] .$$

Maximising the success probability means **staking as little in total as possible**, and bold play gets there
with the fewest, largest bets. Dubins and Savage proved it is optimal for \(p \le 1/2\): \(f\) satisfies
\(p f(x+s) + q f(x-s) \le f(x)\) for every allowed stake \(s\), so under any strategy \(f(X_t)\) is a
supermartingale and no strategy beats \(f(x_0)\). (A value iteration over every integer-stake strategy, for
goals up to 20 units, agrees.) For \(p > 1/2\) the sign flips and you want to stake as much in total as
possible, which is timid play.

### Sanity checks
- \(p = 1/2\): \(f(x) = x\) for any strategy that stops at 0 or 1.
- \(f(x) = P(Y < x)\) where \(Y\) has independent binary digits, each 0 with probability \(p\). For \(p \ne 1/2\) this
  is a strictly increasing function with zero slope almost everywhere.
- $20 to $40 on red: bold \(9/19 \approx 0.474\); timid \(\approx 0.108\), after about 298 bets on average.
- \(n \le 3\): every bold stake is one unit, so the two strategies coincide.

### Usual mistakes
- Staking everything above \(1/2\): a win overshoots and a loss ruins you, so you get \(p\) instead of \(p + q f(2x-1)\).
- Converting \(k/n\) to a float: 53 digits of \(1 - 1/(2^{19} - 1)\), which has runs of eighteen 1s, are not
  enough when \(p\) is small.
- Believing small bets are "safer". Each one is less risky, but together they let the house edge act many more times.
- Comparing two equal probabilities without a margin.

### Follow-ups an interviewer asks next
- Expected number of bets under bold play? (The same digit walk: \(N(x) = 1 + p\,N(2x)\) or \(1 + q\,N(2x - 1)\).)
- Bold play from one third of the goal at roulette? (\(p^2/(1 - pq) = 81/271 \approx 0.299\), below the fair \(1/3\).)
- Is bold play the only optimal strategy? (No. With a goal of 6 and a fortune of 2, staking 1 is exactly as good as staking 2.)
- Favourable game (\(p > 1/2\))? (Bet one unit at a time: the edge now works for you on every bet.)
