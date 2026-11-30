### The idea
Bayes' rule is weighted counting. Give every coin in the bag a weight equal to the chance it would have produced
what you saw, then ask what share of the total weight belongs to double-headed coins. In odds form: posterior
odds = prior odds \(\times\) likelihood ratio, and each head is one more factor of 2.

### Derivation
Write \(N\) for `n_coins`, \(d\) for `n_double`, \(h\) for `heads`. A double-headed coin shows \(h\) heads with
probability 1, a fair one with probability \(2^{-h}\):

$$P(\text{double} \mid h \text{ heads}) = \frac{d \cdot 1}{d \cdot 1 + (N-d)\,2^{-h}} = \frac{d\,2^{h}}{d\,2^{h} + (N-d)}.$$

Odds version: the prior odds are \(d : (N-d)\), every head multiplies them by \(1 / \tfrac12 = 2\), so the
posterior odds are \(d\,2^h : (N-d)\). For one coin in 1000 and ten heads that is \(1024 : 999\), i.e.
\(1024/2023 \approx 0.506\).

Next flip: average over what the coin might be, using the posterior \(q\):

$$P(\text{heads next} \mid h \text{ heads}) = q \cdot 1 + (1-q)\cdot\tfrac12 = \frac{1+q}{2}.$$

### Sanity checks
- \(h = 0\) returns the prior \(d/N\); \(d = 0\) gives 0 and \(d = N\) gives 1 whatever \(h\) is.
- The posterior crosses \(1/2\) when \(2^h \approx (N-d)/d\). A 1-in-1000 coin needs ten heads because
  \(2^{10} = 1024 \approx 999\). With nine heads the odds are \(512 : 999 \approx 1 : 2\), so about \(1/3\).
- The next-flip probability always lies between \(1/2\) and 1; here it is about \(0.753\).

### Usual mistakes
- Answering \(1 - 2^{-h}\): that confuses \(P(\text{data} \mid \text{fair})\) with \(P(\text{fair} \mid \text{data})\) and ignores the prior.
- Doubling the *probability* per head instead of the *odds*.
- Follow-up: saying \(1/2\) "because flips are independent". They are independent given the coin; not knowing
  the coin, a streak is evidence about it.

### Follow-ups an interviewer asks next
- How many heads until you are 99% sure (one coin in 1000)? (Need \(2^h \ge 99 \cdot 999\): \(h = 17\).)
- A tail shows up. Now what? (The posterior drops to 0 at once: a double-headed coin cannot do that.)
- The odd coin is biased with heads probability \(r\) instead of two-headed? (Each head multiplies the odds by
  \(2r\), each tail by \(2(1-r)\).)
- Before flipping, what is the chance of \(h\) heads in a row? (\(\big(d + (N-d)2^{-h}\big)/N\), the denominator above.)
