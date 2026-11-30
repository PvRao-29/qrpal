### The idea
A trailing zero is a factor of the base. In base 10 each zero needs one 2 and one 5, and \(n!\) has far more 2s
than 5s, so the answer is the number of factors of 5 in \(n!\). Counting how often a prime divides a factorial is
a short sum.

### Derivation
**Legendre's formula.** Among \(1, 2, \dots, n\) there are \(\lfloor n/p \rfloor\) multiples of \(p\), each
giving at least one factor of \(p\). The \(\lfloor n/p^2 \rfloor\) multiples of \(p^2\) each give one more, and
so on. The exponent of the prime \(p\) in \(n!\) is

$$v_p(n!) = \left\lfloor \frac{n}{p} \right\rfloor + \left\lfloor \frac{n}{p^2} \right\rfloor +
\left\lfloor \frac{n}{p^3} \right\rfloor + \dots$$

In code: repeatedly replace \(n\) by \(\lfloor n/p \rfloor\) and add it up. That is \(\log_p n\) steps.

**Base 10.** \(v_5(n!) \le v_2(n!)\) always, so the number of zeros is \(v_5(n!)\). For \(n = 100\):
\(20 + 4 = 24\).

**General base.** Factor \(\text{base} = \prod_i p_i^{e_i}\). One zero uses up \(e_i\) copies of each \(p_i\),
so prime \(p_i\) alone allows \(\lfloor v_{p_i}(n!) / e_i \rfloor\) zeros, and the scarcest prime decides:

$$\text{zeros} = \min_i \left\lfloor \frac{v_{p_i}(n!)}{e_i} \right\rfloor .$$

Factor the base by trial division up to \(\sqrt{\text{base}}\); whatever is left above 1 is one more prime.

### Sanity checks
- \(v_5(n!) \approx n/4\): the sum \(n/5 + n/25 + \dots\) is a geometric series with total \(n/4\). So \(100!\)
  has about 25 zeros (24 exactly) and \(1000!\) about 250 (249 exactly).
- More precisely \(v_p(n!) = \dfrac{n - s_p(n)}{p - 1}\), where \(s_p(n)\) is the digit sum of \(n\) in base
  \(p\). For \(n = 100 = 400_5\): \((100 - 4)/4 = 24\).
- Base 16 at \(n = 100\): \(v_2 = 97\), and \(\lfloor 97/4 \rfloor = 24\). The same count as base 10, by coincidence.
- Base 12 at \(n = 100\): \(\lfloor 97/2 \rfloor = 48\) from the 2s and \(v_3 = 48\) from the 3s. A tie.

### Usual mistakes
- Answering \(\lfloor n/5 \rfloor\): this misses the second factor in 25, 50, 75, 100 (it gives 20 for 100).
- Computing \(n!\). At \(n = 10^{18}\) it has about \(1.8 \times 10^{19}\) digits.
- Float arithmetic such as `int(n / 5 ** k)`: wrong above \(2^{53}\). Use `//`.
- In the general base, using only the largest prime factor. For base \(5120 = 2^{10}\cdot 5\) and \(n = 20\),
  the 5s allow 4 zeros but the 2s allow only \(\lfloor 18/10 \rfloor = 1\).
- Forgetting the exponent \(e_i\): base 16 needs four 2s per zero, not one.

### Follow-ups an interviewer asks next
- Smallest \(n\) whose factorial ends in at least \(k\) zeros? (Binary search on \(n\): the count is monotone.)
- Can \(n!\) end in exactly 5 zeros? (No. \(24!\) has 4 and \(25!\) has 6: the count jumps by 2 at multiples of 25.)
- How many digits does \(100!\) have? (\(\lfloor \log_{10} 100! \rfloor + 1 = 158\), by summing logs or Stirling.)
- Is \(\binom{2n}{n}\) even? (Yes for \(n \ge 1\): \(v_2 = \) the number of ones in the binary form of \(n\), by Kummer's theorem.)
