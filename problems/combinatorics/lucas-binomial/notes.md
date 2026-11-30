### The idea
Modulo a prime, raising to the \(p\)-th power is additive: \((1 + x)^p \equiv 1 + x^p\). So \((1 + x)^n\) splits into one factor per
base-\(p\) digit of \(n\), and the coefficient of \(x^k\) splits into one small binomial per digit. Everything about
\(\binom nk \bmod p\) (which entries vanish, how many factors of \(p\) there are) is read off the base-\(p\) digits.

### Derivation
**Lucas.** \(\binom pj \equiv 0\) for \(0 < j < p\), hence \((1+x)^p \equiv 1 + x^p\) and \((1+x)^{p^i} \equiv 1 + x^{p^i}\). With \(n = \sum n_ip^i\),

$$(1+x)^n \equiv \prod_i (1 + x^{p^i})^{n_i},$$

and since each factor contributes multiples of \(p^i\) below \(p^{i+1}\), the coefficient of \(x^k\) is \(\prod_i\binom{n_i}{k_i}\).

**Vanishing entries.** \(\binom nk \not\equiv 0\) iff \(k_i \le n_i\) for all \(i\): \(\prod_i (n_i + 1)\) such \(k\). For \(p = 2\): \(2^{\text{popcount}(n)}\) odd
entries, and \(\binom nk\) is odd iff every 1-bit of \(k\) is a 1-bit of \(n\).

**Kummer.** \(v_p(m!) = \sum_{i \ge 1}\lfloor m/p^i \rfloor = \frac{m - s_p(m)}{p - 1}\) (Legendre), so
\(v_p\binom nk = \frac{s_p(k) + s_p(n-k) - s_p(n)}{p - 1}\), and each carry in \(k + (n - k)\) reduces the digit sum by exactly \(p - 1\):
the valuation is the number of carries.

### Sanity checks
- Pascal's triangle mod 2 is the Sierpiński triangle: rows \(2^j - 1\) are all odd, rows \(2^j\) have only the two ends odd.
- \(v_2\binom{2n}{n}\) = number of 1-bits of \(n\) (adding \(n + n\) carries once per 1-bit).
- If \(n < p\), Lucas is the ordinary formula with one digit.

### Usual mistakes
- \(n!\,(k!)^{-1}((n-k)!)^{-1} \bmod p\) with \(n \ge p\): the inverses do not exist.
- Forgetting that a single digit with \(k_i > n_i\) makes the whole product 0.
- Lucas for prime powers or composite moduli: it does not hold as stated; use Granville's extension or the CRT over
  prime powers.

### Follow-ups an interviewer asks next
- *For which \(n\) is every entry of row \(n\) odd?* \(n = 2^j - 1\).
- *\(\binom{n}{k} \bmod 10^6\)?* Factor the modulus into prime powers, compute each (generalised Lucas), combine with the CRT.
- *Largest power of 2 dividing \(\binom{2n}{n}\) for \(n = 10^{18}\)?* \(2^{s}\) with \(s\) the popcount of \(n\).
