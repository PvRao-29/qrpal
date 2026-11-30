### The idea
In a second-price auction your bid decides **whether** you win, never **what** you pay. So the only question is
which wins you want: exactly those where the price (the best rival bid) is below your value. Bidding your value
gets precisely those. Revenue is then a question about order statistics: the seller collects the second-highest
value, or the reserve.

### Derivation
**Truthful bidding.** Let \(Y\) be the best rival bid. With bid \(b\) you win iff \(Y < b\) and pay \(Y\): profit
\((v - Y)\mathbf 1\{Y < b\}\). Raising \(b\) above \(v\) only adds wins with \(Y \in (v, b)\), each a loss; lowering it
below \(v\) only removes wins with \(Y \in (b, v)\), each a gain. True for every \(Y\), so truth-telling is weakly
dominant. With uniform rivals,

$$u(b) = \int_0^{B}(v - y)\,(n-1)y^{n-2}\,dy = vB^{n-1} - \tfrac{n-1}{n}B^n, \qquad B = \min(b, 1).$$

**Revenue.** Without a reserve it is \(E[V_{(2)}] = \frac{n-1}{n+1}\) (the \(k\)-th largest of \(n\) uniforms has mean
\(\frac{n+1-k}{n+1}\)). With a reserve, either integrate \(P(R > t)\) over \(t\) (it is \(1 - r^n\) below \(r\) and
\(P(\text{two values} > t) = 1 - t^n - n t^{n-1}(1-t)\) above), or use **virtual values**: expected revenue equals
the expected virtual value \(\varphi(v) = v - \frac{1 - F(v)}{f(v)} = 2v - 1\) of the winner, so

$$E[R] = n\int_r^1 (2v - 1)\,v^{n-1}\,dv = \frac{2n(1 - r^{n+1})}{n+1} - (1 - r^n).$$

**Optimal reserve.** The seller's payoff \(E[R] + v_0 r^n\) has derivative \(n r^{n-1}\big(v_0 - (2r - 1)\big)\), so
\(r^* = \frac{1 + v_0}{2}\): set the reserve where the marginal bidder's virtual value equals your own value.

### Sanity checks
- \(n = 1\): revenue \(r(1 - r)\), maximised at \(\tfrac12\): a posted price to one buyer.
- \(n = 2\): \(1/3\) without reserve, \(5/12\) with \(r = \tfrac12\). The seller gains by sometimes not selling.
- \(n \to \infty\): revenue \(\to 1\), and the reserve stops mattering.

### Usual mistakes
- Believing the optimal reserve rises with \(n\). It does not depend on \(n\) at all (for i.i.d. regular values).
- Setting the reserve at the seller's own value. Revenue maximisation takes the marginal sale's lost revenue into
  account; \(r^* > v_0\) whenever \(v_0 < 1\).
- Forgetting that with one bidder the price is the reserve, not 0.
- Thinking truthful bidding needs other bidders to be truthful. It is dominant: optimal whatever they do.

### Follow-ups an interviewer asks next
- *First-price auction revenue?* The same \(\frac{n-1}{n+1}\): revenue equivalence (bidders shade to
  \(\frac{n-1}{n}v\)).
- *Is the reserve efficient?* No: with probability \(r^n\) the item stays unsold although some bidder may value it
  above the seller. Revenue and efficiency trade off.
- *Why do online ad auctions use second-price variants?* Bidders need not model rivals; the seller recovers revenue
  with reserves.
