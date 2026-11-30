### The idea
Caps are hard to count directly but easy to remove: a solution that breaks the cap on \(x_i\) becomes, after
subtracting \(c + 1\) from \(x_i\), an unrestricted solution with a smaller total. Inclusion-exclusion over the set of
broken caps turns the capped count into an alternating sum of plain stars-and-bars counts.

### Derivation
Uncapped: \(\#\{x_1 + \dots + x_r = t,\ x_i \ge 0\} = \binom{t + r - 1}{r - 1}\). Let \(E_i = \{x_i \ge c + 1\}\). For any set
\(S\) of \(j\) variables, the solutions in \(\bigcap_{i \in S} E_i\) are in bijection (subtract \(c+1\) from each) with
uncapped solutions of total \(t - j(c+1)\). So

$$N(t, r, c) = \sum_{j \ge 0} (-1)^j \binom{r}{j}\binom{t - j(c+1) + r - 1}{r - 1},$$

with the terms stopping once \(t - j(c+1) < 0\). Equivalently it is the coefficient of \(x^t\) in
\(\left(\frac{1 - x^{c+1}}{1 - x}\right)^r\): expand the numerator binomially and the denominator by stars and bars.

**Dice.** \(d\) dice with faces \(1..s\): write each face as \(1 + y_i\) with \(0 \le y_i \le s - 1\), so
\(P(\text{sum} = t) = N(t - d, d, s - 1)/s^d\).

**Individual ranges.** Shift every part by its low end; the caps become \(w_i = h_i - l_i\), and the alternating sum
runs over subsets \(S\) with removal \(\sum_{i\in S}(w_i + 1)\). Group subsets by their removal amount first: equal
amounts share one binomial coefficient.

### Sanity checks
- When \(c \ge t\) no cap can bind and only \(j = 0\) survives.
- Symmetry: \(N(t, r, c) = N(rc - t, r, c)\) (replace \(x_i\) by \(c - x_i\)). Two dice: \(\min(t-1, 13-t)/36\).
- Three dice: 10 and 11 are the most likely totals, 27/216 each.
- Coins are two-sided dice: `dice_sum_prob(n, 2, n + k)` is \(\binom{n}{k}/2^n\).

### Usual mistakes
- Subtracting \(c\) instead of \(c + 1\) (the event "too big" is \(x_i \ge c + 1\)).
- Forgetting the dice shift and counting faces as \(0..s-1\) with total \(t\).
- Doing the alternating sum in floats: for 300 dice the terms reach \(10^{400}\) while the answer is far
  smaller, and the cancellation destroys every digit.
- Looping a DP over the total when the total is \(10^{12}\).

### Follow-ups an interviewer asks next
- *Most likely total of \(d\) dice?* The middle, \(\lfloor d(s+1)/2 \rfloor\) (and its mirror), by the symmetry and
  unimodality of the coefficients.
- *Normal approximation?* Mean \(d(s+1)/2\), variance \(d(s^2 - 1)/12\); the continuity correction matters for small \(d\).
- *Solutions with \(x_i \ge 1\) and \(x_i \le c\)?* Shift by one first: \(N(t - r, r, c - 1)\).
