### The idea
Match a function's value and derivatives at one point and you get a polynomial that hugs it nearby. The
coefficients come straight from the derivatives, and for \(e^x\) and \((1+x)^a\) the derivatives are easy.

### Derivation
For a polynomial \(T(x) = c_0 + c_1 x + c_2 x^2 + \dots\), differentiating \(k\) times and setting \(x = 0\) gives
\(T^{(k)}(0) = k!\,c_k\). Demanding \(T^{(k)}(0) = f^{(k)}(0)\) forces

$$c_k = \frac{f^{(k)}(0)}{k!}, \qquad f(x) \approx \sum_{k=0}^{n} \frac{f^{(k)}(0)}{k!}\,x^k .$$

**Exponential.** Every derivative of \(e^x\) is \(e^x\), which is 1 at 0:

$$T_n(x) = \sum_{k=0}^{n} \frac{x^k}{k!}, \qquad \text{term}_k = \text{term}_{k-1} \cdot \frac{x}{k}.$$

The recurrence is the way to compute it: one multiplication per term, and no huge powers or factorials.

**Error.** The remainder is \(\dfrac{e^{\xi}\,x^{n+1}}{(n+1)!}\) for some \(\xi\) between 0 and \(x\): roughly the
first term left out. Because \((n+1)!\) eventually beats any power, the series converges for every \(x\), but for
large \(|x|\) the terms grow before they shrink (they peak near \(k \approx |x|\)).

**Binomial series.** \(f(x) = (1+x)^a\) has \(f^{(k)}(0) = a(a-1)\cdots(a-k+1)\):

$$(1+x)^a \approx 1 + ax + \frac{a(a-1)}{2}x^2 + \frac{a(a-1)(a-2)}{6}x^3 + \dots, \qquad
\text{term}_k = \text{term}_{k-1}\cdot\frac{(a-k+1)\,x}{k}.$$

For a whole number \(a\) the factor \((a - k + 1)\) hits zero at \(k = a + 1\) and the series stops: the ordinary
binomial theorem. Otherwise it goes on for ever and converges for \(|x| < 1\).

### Sanity checks
- \(e \approx 1 + 1 + \tfrac12 + \tfrac16 + \tfrac1{24} = 2.7083\); each further term adds about one more digit.
- \(\sqrt{1.02} \approx 1 + 0.01 - 0.00005 = 1.00995\) (true 1.0099505).
- \(0.98^{10} \approx 1 - 0.2 + 45 \times 0.0004 = 0.818\) (true 0.8171). First order alone says 0.80.
- The error of an order-\(m\) approximation scales like \(x^{m+1}\): halve \(x\) and a second-order estimate
  gets 8 times better.

### Usual mistakes
- Off by one: degree \(n\) means \(n + 1\) terms.
- Using \(\binom{a}{k}\) from an integer routine. \(a\) need not be an integer; use the falling product.
- In `terms_needed`, stopping when the next *term* is below `eps`. The error is the whole tail, not one term.
  For \(x = 1\) and `eps` \(= 0.05\) the first term below 0.05 is \(x^4/4! = 0.042\), which would suggest
  degree 3, but the error of \(T_3\) is 0.052.
- For negative \(x\), assuming the error falls from the start. At \(x = -5\) the degree-0 error is 0.99 and the
  degree-1 error is 4.0.
- Summing the series for large negative \(x\) at all: huge terms of alternating sign cancel and digits are lost.
  Compute \(1 / e^{|x|}\) instead.

### Follow-ups an interviewer asks next
- First terms of \(\ln(1+x)\)? (\(x - \tfrac{x^2}{2} + \tfrac{x^3}{3} - \dots\), valid for \(-1 < x \le 1\).)
- Why does \(E[\ln(1+R)] \approx \mu - \sigma^2/2\)? (Second-order Taylor of the log; the second moment is \(\approx \sigma^2\).)
- Estimate \(e^{-0.1}\) to four decimals? (\(1 - 0.1 + 0.005 - 0.000167 = 0.9048\).)
- How do libraries compute \(e^x\) for large \(x\)? (Write \(x = k\ln 2 + r\) with small \(r\); series for \(e^r\), then shift by \(2^k\).)
