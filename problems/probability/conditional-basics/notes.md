### The idea
Conditioning means: throw away every outcome the information rules out, then renormalise what is left,
\(P(A \mid B) = P(A \cap B) / P(B)\). The work is in being honest about what the information is. "At least one
is heads" removes one outcome (all tails) and nothing else. "The face I see is an A" is a statement about a
face, so the outcomes to count are faces.

### Derivation
**Coins.** "All heads" lies inside "at least one head", so the intersection is just "all heads":

$$P(\text{all heads} \mid \text{at least one}) = \frac{p^n}{1 - (1-p)^n}, \qquad \text{fair coins: } \frac{2^{-n}}{1 - 2^{-n}} = \frac{1}{2^n - 1}.$$

For two fair coins the surviving outcomes are HH, HT, TH, equally likely, and one of them is HH: \(1/3\).

**Cards.** Write \(a\) for `both_a` and \(m\) for `mixed`. Drawing a card and then a face makes each of the
\(2 \times (\text{number of cards})\) faces equally likely. A faces: two on each A/A card, one on each mixed
card. The hidden face is an A exactly when the visible one belongs to an A/A card:

$$P(\text{other side A} \mid \text{see A}) = \frac{2a}{2a + m}.$$

In odds: the prior is \(a : m\), and an A/A card shows an A twice as often as a mixed one, so the likelihood
ratio is 2 and the posterior odds are \(2a : m\).

### Sanity checks
- \(n = 1\) gives 1; \(p = 1\) gives 1; as \(p \to 0\) the answer tends to \(p^{n-1}/n\), which is small.
- Told instead "the **first** coin is heads", the answer is \(p^{n-1}\) (\(1/2\) for two fair coins). Naming a
  coin removes more outcomes than "at least one" does.
- Three pancakes: three burnt faces, two of them on the pancake burnt on both sides: \(2/3\).

### Usual mistakes
- \(1/2\) for two coins: fixing one coin as "the head" when no particular coin was identified.
- \(1/2\) for the pancakes: counting cards (A/A or mixed) instead of faces.
- Dividing by \(P(B)\) when it is zero.

### Follow-ups an interviewer asks next
- You glimpse one coin at random and it is heads. Now what? (\(p^{n-1}\): the way you learned it picks out a coin.)
- Given at least one head among \(n\) fair coins, expected number of heads? (\(\frac{n/2}{1 - 2^{-n}}\).)
- At least **two** heads among three fair coins: chance of three? (\(1/4\): HHH against HHT, HTH, THH.)
- Two children, at least one is a boy born on a Tuesday: both boys? (\(13/27\) if families were filtered on that fact.)
