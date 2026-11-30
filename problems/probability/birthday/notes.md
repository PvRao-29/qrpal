### The idea
Both questions are easy through the complement "no match so far", built one person at a time. The only
difference is what a newcomer has to avoid: every birthday already in the room, or just yours.

### Derivation
**Some pair.** Person \(i+1\) must avoid the \(i\) days already used:

$$P(\text{no match}) = \prod_{i=0}^{n-1}\Big(1 - \frac{i}{d}\Big) = \frac{d!}{(d-n)!\,d^{\,n}}, \qquad P(\text{shared}) = 1 - P(\text{no match}),$$

and the answer is exactly 1 once \(n > d\). Using \(\ln(1-x) \approx -x\), \(P(\text{no match}) \approx e^{-n(n-1)/(2d)}\),
so even odds arrive near \(n \approx \sqrt{2 d \ln 2} \approx 1.18\sqrt d\) (22.5 for \(d = 365\), hence 23).

**Your birthday.** Each of the \(n\) others independently misses your day with probability \(1 - 1/d\):

$$P(\text{birthmate}) = 1 - \Big(1 - \frac1d\Big)^{n}, \qquad n_{\min} = \left\lceil \frac{\ln(1-q)}{\ln(1 - 1/d)} \right\rceil \approx d \ln\frac{1}{1-q}.$$

For \(q = 1/2\) that is \(d \ln 2 \approx 0.693\,d\), i.e. 253 when \(d = 365\). No finite \(n\) gives certainty.

### Sanity checks
- **Why 253 and not 365/2.** \(n/d\) would be right if the others had \(n\) *different* birthdays. They overlap, so
  253 people cover far fewer than 253 days; the expected fraction of the calendar they cover is exactly
  \(1 - (1 - 1/d)^n\), and covering half of it takes \(d \ln 2\) people, not \(d/2\).
- **Pairs.** 23 people contain \(\binom{23}{2} = 253\) pairs. The pair question with 23 people gives a match as
  many chances as the birthmate question with 253 people, which is why both sit at one half.
- `prob_shared(2, d)` and `prob_birthmate(1, d)` are both \(1/d\).

### Usual mistakes
- Answering \(n/d\) or \(\binom n2 / d\). The second is the expected number of matching pairs: a good
  approximation while it is small, but it passes 1.
- Quoting "23 people" for the birthmate question.
- An off-by-one in the product: \(n\) people give factors \(i = 0, \dots, n-1\).
- At \(q = 1\), looping until `1 - product >= 1`: the product rounds away long before \(n = d + 1\).

### Follow-ups an interviewer asks next
- Expected number of matching pairs among \(n\) people? (\(\binom n2 / d\) by linearity; about 0.69 at \(n = 23\).)
- Real birthdays are not uniform. Does that help or hurt? (It makes a match more likely; uniform is the worst case.)
- How many people until every day of the year is somebody's birthday? (Coupon collector: \(d H_d \approx 2365\).)
- A shared birthday among three people at even odds? (88 people for \(d = 365\); there is no neat closed form.)
