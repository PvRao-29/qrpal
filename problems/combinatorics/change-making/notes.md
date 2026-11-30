### The idea
A generating function turns "choose how many of each coin" into multiplication: denomination \(c\) used \(j\) times
contributes \(x^{jc}\), so all the choices for that coin are \(1 + x^c + x^{2c} + \dots = 1/(1 - x^c)\), and the number of
ways is the coefficient of \(x^{\text{amount}}\) in the product over coins. The DP is just that product computed one
factor at a time, truncated at the amount.

### Derivation
**Unordered.** \(A(x) = \prod_c \frac{1}{1 - x^c}\). Multiplying a truncated series \(a\) by \(1/(1 - x^c)\) means \(b = a + x^c b\),
i.e. \(b_s = a_s + b_{s-c}\): an ascending in-place pass `a[s] += a[s - c]`. Coins in the outer loop, amounts inner.

**Ordered.** A sequence is empty or a first coin followed by a sequence: \(A = 1 + P(x)A\) with \(P = \sum_c x^c\), so
\(A = 1/(1 - P)\) and \(a_s = \sum_c a_{s-c}\). Amounts in the outer loop, coins inner. (Swapping the loops of the
unordered DP gives this one: the loop order decides whether order matters.)

**Limited.** \(1 + x^c + \dots + x^{mc} = \frac{1 - x^{(m+1)c}}{1 - x^c}\). Multiply by the numerator with a descending pass
`a[s] -= a[s - (m+1)c]`, then divide by the denominator with the ascending pass. Cost \(O(\text{amount})\) per coin
regardless of \(m\).

### Sanity checks
- US coins to a dollar: 292. With only 1 and 2: \(\lfloor n/2 \rfloor + 1\) unordered, Fibonacci ordered.
- Every coin from 1 to \(n\), unordered, is the partition number \(p(n)\); one of each is distinct-part partitions.
- All denominations \(1..n\), ordered: \(2^{n-1}\) compositions.
- Limits of \(10^9\) change nothing when they exceed amount / c.

### Usual mistakes
- Amounts in the outer loop for the unordered count: it counts \(1 + 2\) and \(2 + 1\) twice.
- A 2D table over (coin, amount) when 1D suffices; at \(10^5 \times 50\) it is memory, not just time.
- An inner loop \(j = 0..m\) for the limited version: \(O(\text{amount} \times m)\) per coin.
- Forgetting `% mod` until the end: the counts have thousands of digits.

### Follow-ups an interviewer asks next
- *Fewest coins to make the amount?* Same DP over the (min, +) semiring; greedy works for US coins but not in general
  (coins 1, 3, 4 and amount 6).
- *Huge amount (\(10^{18}\)) with fixed coins?* The generating function is rational, so the counts satisfy a linear
  recurrence of order \(\sum c\): a matrix or polynomial power.
- *How fast does the unordered count grow?* For fixed coins, like \(\text{amount}^{r-1}/((r-1)!\prod c)\) with \(r\) coins (when the
  gcd is 1).
