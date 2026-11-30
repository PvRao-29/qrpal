### The idea
Your signal is one piece of evidence about a value everybody shares. You only win when every rival's evidence is
weaker than yours, so the event "I won" lowers the value you should expect. A naive bidder ignores that and
systematically overpays: the winner's curse. In a second-price auction the fix is to ask what the item is worth in
the one situation where your bid matters, a tie with the best rival.

### Derivation
**Conditional value.** Given your signal \(x\) and the best rival signal \(Y = y\), the other \(n - 2\) signals are
independent uniforms below \(y\), mean \(y/2\):

$$E[V \mid x, Y = y] = \frac{x + y + (n-2)\,y/2}{n} = \frac{x}{n} + \frac{y}{2}.$$

**Equilibrium.** If rivals use an increasing \(b\), you pay \(b(Y)\) when you win. Bidding \(b(x)\) with
\(b(x) = E[V \mid x, Y = x]\) means: you win exactly when \(Y < x\), and for every such \(Y\) the price \(b(Y) =
Y/n + Y/2\) is below the conditional value \(x/n + Y/2\). Raising your bid adds wins with \(Y > x\), where the price
exceeds the value; lowering it gives up profitable wins. So

$$b(s) = \frac{s}{n} + \frac{s}{2} = \frac{n+2}{2n}\,s, \qquad \text{naive: } E[V \mid s] = \frac{s}{n} + \frac{n-1}{2n}.$$

**Profit.** For linear strategies \(\alpha t + \gamma\), you win iff \(Y < \psi(x)\) and
\(E[\text{profit} \mid x] = \int_0^{Z}\big(\tfrac{x}{n} + \tfrac{y}{2} - \alpha_o y - \gamma_o\big)(n-1)y^{n-2}\,dy\)
with \(Z = \min(1, \max(0, \psi(x)))\): a polynomial on at most three pieces of \([0, 1]\).

In equilibrium the winner earns \(\big(X_{(1)} - X_{(2)}\big)/n\), mean \(\frac{1}{n(n+1)}\), so each bidder expects
\(\frac{1}{n^2(n+1)}\).

### Sanity checks
- \(n = 2\): equilibrium \(b(s) = s\), profit \(1/12\) each; naive profit \(1/24\).
- Naive bidders: profit 0 at \(n = 3\), \(-1/160\) at \(n = 4\), \(-1/150\) at \(n = 5\). More rivals make winning worse
  news.
- The equilibrium bid falls towards \(s/2\) as \(n\) grows, although your estimate of \(V\) stays near \(1/2\).

### Usual mistakes
- Bidding \(E[V \mid s]\), the unconditional estimate.
- Conditioning on "I win" (\(Y < s\)) instead of "I am pivotal" (\(Y = s\)) in a second-price auction. Conditioning on
  winning is the first-price logic.
- Forgetting that the other \(n - 2\) signals are informative too: given \(Y = y\) they average \(y/2\), not \(1/2\).

### Follow-ups an interviewer asks next
- *How is this a trading problem?* Quoting a price that only the better-informed hit is the same curse: fills are
  adversely selected. Compare the market-making problems on adverse selection.
- *First-price or English?* With affiliated signals, the English and second-price auctions raise more revenue than
  first price (the linkage principle): the price is tied to more of the information.
- *Mineral rights model, \(s_i = V + \varepsilon_i\)?* Same logic; the shading grows with \(n\) and with the noise.
