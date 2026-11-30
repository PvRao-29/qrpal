### The idea
In a mixed equilibrium a player must be indifferent between quitting now and staying one more round. Quitting is
worth 0, so staying must be worth 0 too: the chance that the rival quits this round, times the prize, has to pay
exactly for one more round of costs. That pins down the **rival's** quitting rate, not your own. With a deadline,
the end of the game is worth something, so near it nobody quits, and the fighting happens earlier.

### Derivation
**Stationary equilibrium.** Continuation values are 0 (quitting is always in the support). Player 1 is indifferent
iff \(q_2V_1 = (1 - q_2)c_1\):

$$q_2 = \frac{c_1}{V_1 + c_1}, \qquad q_1 = \frac{c_2}{V_2 + c_2}.$$

Each round ends with "1 wins" w.p. \((1-q_1)q_2\), "2 wins" w.p. \(q_1(1-q_2)\), "nobody" w.p. \(q_1q_2\), and continues
w.p. \(r = (1-q_1)(1-q_2)\). So \(P(1\text{ wins}) = \frac{(1-q_1)q_2}{1-r}\), and the number of costly rounds is
geometric with mean \(\frac{r}{1-r}\). Both players expect 0, hence
\(E[\text{costs}] = V_1P(1\text{ wins}) + V_2P(2\text{ wins})\): the fight burns the whole expected prize.

**Deadline.** Backward induction with \(W_{T+1} = V/2\). In round \(t\) the stage game is a game of chicken when
\(W_{t+1} < c\) (its symmetric equilibrium mixes, with \(q_t = \frac{c - W_{t+1}}{V + c - W_{t+1}}\) and \(W_t = 0\)) and
has staying dominant otherwise (\(q_t = 0\), \(W_t = W_{t+1} - c\)). Going back from the deadline, \(W\) falls by \(c\)
per round until it drops below \(c\); one transition round mixes at a lower rate; before that every round mixes at the
stationary rate \(\frac{c}{V + c}\).

### Sanity checks
- Symmetric, \(V = 10, c = 1\): \(q = 1/11\), each wins w.p. \(10/21\), nobody w.p. \(1/21\), expected cost \(200/21\).
- \(V_1 = 8, V_2 = 2\), \(c = 1\): player 1 quits w.p. \(1/3\) and wins only \(2/11\) of the time. The player who cares
  more fights less, because their rate keeps the **other** indifferent.
- Deadline close enough (\(V/2 \ge Tc\)): nobody quits and each gets \(V/2 - Tc\).

### Usual mistakes
- Solving for \(q_1\) from player 1's own indifference.
- Forgetting the "both quit" outcome when counting where the probability goes.
- Expecting the stationary equilibrium to be the only one: there are also pure asymmetric equilibria (one player
  never quits, the other quits at once), and with a deadline the symmetric one is what the problem asks for.

### Follow-ups an interviewer asks next
- *Continuous time?* Player \(i\) quits at a constant hazard rate \(c_j/V_j\), set by the rival \(j\)'s
  indifference; expected payoffs are again zero.
- *Private values?* Each player's quitting time increases with their value, so the higher value wins. It is an
  auction in which both players pay the losing bid, and revenue equivalence says the total expected payment is the
  same as in a second-price auction.
- *Where does this show up in markets?* Price wars, a standoff between two liquidity providers on the same level,
  and holding out in a negotiation.
