### The idea
Each model is "best response to a best response", with a different strategic variable. Quantities (Cournot) leave
each firm facing a residual demand, so markups survive. Prices (Bertrand) with identical goods make undercutting
irresistible, so price falls to the second-lowest cost. Moving first (Stackelberg) lets the leader commit to a large
quantity, which the follower accommodates by shrinking.

### Derivation
**Cournot.** Firm \(i\) maximises \((a - bQ - c_i)q_i\): \(a - c_i - bQ - bq_i = 0\), i.e. \(q_i = (P - c_i)/b\). Summing
over the \(k\) active firms, \(bQ = kP - \sum c_i\), and with \(P = a - bQ\):

$$P = \frac{a + \sum_{\text{active}} c_i}{k + 1}, \qquad q_i = \frac{P - c_i}{b}, \qquad \pi_i = \frac{(P - c_i)^2}{b}.$$

A firm is active iff \(c_i < P\). Add firms from the cheapest; stop at the first that would not be active. Symmetric
costs: \(P = \frac{a + nc}{n+1} \to c\) as \(n \to \infty\).

**Bertrand.** Any price above the rival's cost is undercut; a price below your own cost loses money. With equal
costs the only equilibrium is \(p = c\) (two firms are enough for the competitive outcome). With \(c_1 < c_2\) the
cheaper firm takes the market at (just below) \(c_2\), unless its monopoly price \(\frac{a + c_1}{2}\) is lower.

**Stackelberg.** Follower: \(q_F = \max\big(0, \frac{a - c_F - bq_L}{2b}\big)\). Substituting, the leader faces price
\(\frac{a + c_F - bq_L}{2}\) while the follower is in, so

$$q_L = \frac{a + c_F - 2c_L}{2b}, \quad q_F = \frac{a + 2c_L - 3c_F}{4b}\quad(\text{interior case}).$$

If that \(q_L\) exceeds \(q_D = \frac{a - c_F}{b}\), the follower is out anyway: the leader produces
\(\max\big(q_D, \frac{a - c_L}{2b}\big)\), a limit quantity or the monopoly quantity.

### Sanity checks
- Symmetric duopoly (\(a = 100, b = 1, c = 10\)): Cournot 30 each at 40; Stackelberg 45 and 22.5 at 32.5; Bertrand 45
  each at 10. Total output rises from Cournot to Stackelberg to Bertrand.
- Leader profit 1012.5 > Cournot 900 > follower 506.25: commitment is valuable, being second is costly.
- Raising one firm's cost in Cournot raises the rivals' output and profit.

### Usual mistakes
- Allowing negative quantities for a high-cost firm instead of re-solving without it.
- In Stackelberg, plugging in the Cournot reaction of the leader too (that is Cournot again).
- Forgetting the follower's non-negativity: the interior formula can give \(q_F < 0\).
- Expecting Bertrand to keep a markup with symmetric firms.

### Follow-ups an interviewer asks next
- *How do you escape the Bertrand paradox?* Capacity constraints (Kreps–Scheinkman gives Cournot outcomes),
  differentiated products, repeated interaction (tacit collusion).
- *Collusion?* A cartel would produce the monopoly quantity \(\frac{a - c}{2b}\) in total; each member gains from
  cheating, which is why cartels need punishment strategies.
- *Market making link?* Competing dealers quoting prices are Bertrand competitors: spreads collapse to cost unless
  there is adverse selection, inventory risk or a speed advantage.
