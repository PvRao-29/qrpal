### The idea
A responder accepts anything worth at least what rejecting gets them, and rejecting gets them their own proposal
next round, discounted. So every proposer offers exactly that and keeps the rest; nobody ever rejects. With a last
round the chain unwinds from the end; without one, the game looks the same every two rounds, so the shares solve
two linear equations.

### Derivation
Let \(x\) be what player 1 keeps when proposing and \(y\) what player 2 keeps when proposing. Indifference of the
responder:

$$1 - x = \delta_2\,y, \qquad 1 - y = \delta_1\,x \quad\Longrightarrow\quad
x = \frac{1 - \delta_2}{1 - \delta_1\delta_2}, \qquad 1 - x = \frac{\delta_2(1 - \delta_1)}{1 - \delta_1\delta_2}.$$

(Uniqueness: Shaked and Sutton's argument bounds the supremum and infimum of player 1's equilibrium payoffs by the
same two equations.)

**Finite horizon.** The last proposer takes everything, and \(s_t = 1 - \delta_{\text{resp}}\,s_{t+1}\). Two steps at
a time, \(s_1 = (1 - \delta_2) + D\,s_3\) with \(D = \delta_1\delta_2\), so for \(T = 2m + 1\)

$$s_1 = (1 - \delta_2)\frac{1 - D^m}{1 - D} + D^m,$$

and for \(T = 2m\) the last term is absent. Odd horizons give player 1 slightly more than the limit, even ones
slightly less; the gap shrinks like \(D^{T/2}\).

### Sanity checks
- \(\delta_1 = \delta_2 = \delta\): \(\frac{1}{1 + \delta} > \tfrac12\), the first-mover advantage, which vanishes as
  \(\delta \to 1\).
- \(\delta_i = e^{-r_i h}\) with \(h \to 0\): player 1's share tends to \(\frac{r_2}{r_1 + r_2}\). Relative patience is
  bargaining power.
- \(\delta_2 = 0\): player 2 takes anything now, so player 1 keeps everything.

### Usual mistakes
- Swapping the discount factors: player 1's share depends on \(1 - \delta_2\), the **responder's** impatience.
- Allowing delay in equilibrium. With complete information there is none; real-world delays need private
  information or commitment problems.
- Computing \(1 - \delta_1\delta_2\) directly when both are \(1 - 10^{-6}\): the cancellation costs digits; write it as
  \((1 - \delta_1) + \delta_1(1 - \delta_2)\).

### Follow-ups an interviewer asks next
- *Outside options?* An outside option worth less than what the player gets anyway is irrelevant; one worth more
  sets the share exactly at the option (the outside option principle), not "split the difference".
- *Risk of breakdown instead of discounting?* A probability \(p\) of the talks collapsing after each rejection acts
  like \(\delta = 1 - p\).
- *Nash bargaining?* The \(h \to 0\) limit of Rubinstein maximises \(u_1^{r_2}u_2^{r_1}\), an asymmetric Nash
  bargaining solution.
