### The idea
Raising your bid wins more often but leaves less profit per win. At the equilibrium the two effects balance for
every value, which gives a differential equation for \(b(v)\). Its solution has a clean reading: you bid what you
would expect to pay in a second-price auction **if you won**, the expected highest rival value given that it is
below yours. That is also why both auctions raise the same revenue.

### Derivation
Let \(G(x) = F(x)^{n-1} = x^{k}\), \(k = a(n-1)\): the chance that all rivals are below \(x\). If rivals use an
increasing \(b\), bidding \(b(z)\) wins with probability \(G(z)\), so a bidder of value \(v\) earns
\(\pi(z) = (v - b(z))G(z)\). Optimality at \(z = v\):

$$-b'(v)G(v) + (v - b(v))g(v) = 0 \iff \frac{d}{dv}\big[b(v)G(v)\big] = v\,g(v).$$

With \(b(r) = r\) (the marginal type bids the reserve and earns nothing):

$$b(v) = \frac{rG(r) + \int_r^v x\,g(x)\,dx}{G(v)} = v - \frac{\int_r^v G(x)\,dx}{G(v)} = v - \frac{v^{k+1} - r^{k+1}}{(k+1)v^k}.$$

Without a reserve, \(b(v) = \frac{k}{k+1}v\): \(\frac{n-1}{n}v\) for uniform values.

**Envelope theorem.** \(U(v) = \max_z \pi(z)\) has \(U'(v) = G(v)\), so \(U(v) = \int_r^v G\): the profit of a type
depends only on how often it wins, not on the auction format.

**Revenue equivalence.** Any two auctions with the same allocation (highest value wins, if above \(r\)) and the same
\(U(r) = 0\) give every type the same \(U(v)\), hence the same expected payment \(vG(v) - U(v)\), hence the same
revenue. For these values,
\(E[R] = n\big[\frac{(a+1)(1 - r^{an+1})}{an+1} - \frac{1 - r^{k+1}}{k+1}\big]\).

### Sanity checks
- \(n = 1\): you bid the reserve.
- \(n \to \infty\): \(b(v) \to v\); competition removes the shading.
- Uniform, \(n = 3\): revenue \(\tfrac12 = E[V_{(2)}]\) in both formats.

### Usual mistakes
- Shading by a fixed amount, or by \(1/n\) of the value for every distribution: with \(F = v^a\) the factor is
  \(\frac{a(n-1)}{a(n-1)+1}\), so it depends on the shape.
- Forgetting the boundary condition: with a reserve, \(b(r) = r\), not \(b(0) = 0\).
- Concluding that the first-price auction raises more because bids are paid in full. Bids are lower; the two effects
  cancel exactly.

### Follow-ups an interviewer asks next
- *When does revenue equivalence fail?* Risk-averse bidders (first price raises more: they shade less), asymmetric
  bidders, budget constraints, correlated or common values (the second-price and English auctions raise more, by the
  linkage principle).
- *Dutch auction?* Strategically identical to the first-price sealed bid.
- *Treasury auctions:* discriminatory (pay your bid) vs uniform price; the same trade-off between shading and
  paying the bid, with multiple units.
