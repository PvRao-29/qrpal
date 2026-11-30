### The idea
The money you have already won is sunk: what matters for the decision is only what is still face down. So the
state is \((r, b)\), the red and black cards left, and \(V(r, b)\) is the expected **future** winnings under
optimal play. Stopping is worth 0 more; you turn a card only if the continuation is worth more than that.

### Derivation
$$V(r, b) = \max\Big(0,\ \frac{r}{r+b}\big(1 + V(r-1, b)\big) + \frac{b}{r+b}\big(-1 + V(r, b-1)\big)\Big),$$

with \(V(0, b) = 0\) (only losses left) and \(V(r, 0) = r\) (only wins left). Fill the table for increasing
\(r\) and \(b\); the answer is \(V(\text{red}, \text{black})\).

Small cases by hand: \(V(1,1) = \tfrac12(1 + 0) + \tfrac12(-1 + 1) = \tfrac12\);
\(V(1,2) = \max\big(0, \tfrac13(1) + \tfrac23(-1 + \tfrac12)\big) = 0\);
\(V(2,1) = \tfrac23(1 + \tfrac12) + \tfrac13(-1 + 2) = \tfrac43\);
\(V(2,2) = \tfrac12(1 + 0) + \tfrac12(-1 + \tfrac43) = \tfrac23\).

**Bet on the next card.** Betting now wins with probability \(m = \frac{r}{r+b}\), the fraction of red among the
face-down cards. Turn one more card first and the fraction becomes

$$\frac{r}{r+b}\cdot\frac{r-1}{r+b-1} + \frac{b}{r+b}\cdot\frac{r}{r+b-1} = \frac{r}{r+b}$$

on average. So \(m\) is a martingale, and at any stopping moment its expected value is its starting value.
Every rule wins with probability \(\frac{r}{r+b}\); the game is worth \(\frac{r-b}{r+b}\) however you play. A
second way to see it: given what you have seen, the next card and the last card are equally likely to be red,
so you may as well always bet on the last card.

### Sanity checks
- **Free lower bound.** Turning every card nets exactly \(r - b\), so \(V(r, b) \ge \max(0, r - b)\). In a
  balanced deck you can always get back to 0, which is why a losing run is never a reason to quit: you stop
  only when you are ahead.
- A standard deck is worth \(\tfrac{41984711742427}{15997372030584} \approx 2.6245\).
- Size: the running score of a balanced deck is a random walk tied to return to 0 (a discrete Brownian
  bridge) whose typical excursion is of order \(\sqrt{N}\) for \(N\) cards. The value grows like
  \(0.37\sqrt{N}\): \(0.37\sqrt{52} \approx 2.67\).
- Stopping the first time you are 1 ahead earns only \(\tfrac{n}{n+1}\) (0.96 for 26 and 26), far below optimal.

### Usual mistakes
- "The deck sums to zero, so the game is worth zero." The option to stop is what has value.
- Leaving out the \(\max(0, \cdot)\) at interior states, or the boundary \(V(r, 0) = r\).
- Carrying current winnings in the state. It is harmless but squares the work, and suggests you have not seen
  that the decision ignores sunk gains.
- In the follow-up, expecting a clever rule to beat \(\tfrac12\) on a standard deck. Waiting for a red-rich deck
  works when it happens, and is paid for by the times it never does.

### Follow-ups an interviewer asks next
- When exactly do you stop in the first game? (When \(V(r, b) = 0\). For a balanced deck that is when your lead
  \(b - r\) reaches roughly \(0.84\sqrt{\text{cards left}}\): a lead of 2 with 8 cards left, 4 with 20 left, 6
  with 40 left.)
- Why is stopping valuable in one game and worthless in the other? (In the first, the payoff is your running
  total, which you can lock in when it is high. In the second, the payoff is one future card, whose odds are a
  martingale.)
- What if each card costs a small fee to turn? (Subtract the fee inside the continuation term; the stopping
  region grows.)
