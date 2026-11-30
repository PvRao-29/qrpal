### The idea
Repeated betting multiplies wealth, so what compounds is \(E[\log S]\). Fully invested, \(\log_2(b_i o_i)\) splits into
a part that depends only on the odds and a part that depends only on how your bets compare with the true
probabilities, and that second part is a relative entropy. With cash allowed, the KKT conditions say exactly which
horses are worth backing.

### Derivation
**Fully invested.** With \(\sum b_i = 1\):
$$W(b) = \sum_i p_i \log_2(b_i o_i) = \sum_i p_i \log_2(p_i o_i) - \sum_i p_i \log_2\frac{p_i}{b_i} = W(p) - D(p\,\|\,b).$$
\(D \ge 0\) with equality iff \(b = p\): bet in proportion to the win probabilities, whatever the odds, and the
optimum is \(W^* = \sum p_i \log_2(p_i o_i)\). The shortfall of any other bet is \(D(p\,\|\,b)\) bits per race,
independent of the odds. Writing \(r_i = 1/o_i\) for fair odds, \(W^* = D(p\,\|\,r)\): you grow exactly as fast as your
model beats the bookmaker's, in KL.

**With cash.** Maximise \(\sum p_i \ln(c + b_i o_i)\) subject to \(c + \sum b_i = 1\), all \(\ge 0\). The objective is
concave, so the KKT conditions are sufficient. With multiplier \(\lambda\):
- a backed horse: \(p_i o_i / S_i = \lambda\); an unbacked one: \(p_i o_i / c \le \lambda\);
- cash, if held: \(\sum_i p_i / S_i = \lambda\).

Summing \(b_i = p_i/\lambda - c/o_i\) over the backed set \(B\) and using the budget gives \(\lambda = 1\) when
\(c > 0\) and \(c = R(B) = \dfrac{1 - \sum_{B} p_i}{1 - \sum_{B} 1/o_i}\). A horse is backed iff \(p_i o_i > R\). Sorting by
\(p_i o_i\) and adding horses while \(p_k o_k > R\) finds the self-consistent set (Kelly's 1956 rule). Each new horse
lowers \(R\), so a horse with \(p_i o_i < 1\) can still be worth backing once others are in: its bet hedges the cash.

**No track take.** If \(\sum 1/o_i \le 1\), betting \(c/o_i\) on every horse pays \(c\) on every outcome for at most \(c\),
so cash is (weakly) dominated: \(c = 0\), \(b = p\).

**Numerics.** For bets close to \(p\), \(W(p) - W(b)\) subtracts two nearly equal numbers; compute
\(\sum p_i \log(p_i/b_i)\) directly.

### Sanity checks
- Two horses, one with an edge: \(c = (1 - p)/(1 - 1/o)\) and \(b = p - (1 - p)/(o - 1)\), the binary Kelly fraction
  \(p - q/\text{net odds}\).
- Uniform \(m\)-for-1 odds: \(W^* = \log_2 m - H(p)\). A race you can predict well (low entropy) is worth more.
- Fair odds and \(b = p\): \(W = 0\); the bookmaker knows what you know.

### Usual mistakes
- Betting everything on the horse with the best \(p_i o_i\): it maximises expected wealth and goes broke almost
  surely.
- Backing exactly the horses with \(p_i o_i > 1\): the threshold is \(R \le 1\), which falls as horses are added.
- Forgetting the cash in the wealth factor (\(S_i = b_i o_i\) instead of \(c + b_i o_i\)).
- Computing the shortfall as a difference of two rates.

### Follow-ups an interviewer asks next
- *You believe \(q\) but the truth is \(p\)?* Fully invested, you lose \(D(p\,\|\,q)\) bits per race against the
  optimum: model error has a price in growth.
- *What does side information about the race buy?* Exactly the mutual information, in bits per race (the next
  problem).
- *Why bet a fraction of Kelly?* Your \(p\) is an estimate. Near the optimum, growth falls off quadratically in the
  bet size (in the Gaussian approximation half Kelly keeps 3/4 of the growth and twice Kelly keeps none), so
  shading toward cash costs little when the edge is real and saves a lot when it was overestimated.
