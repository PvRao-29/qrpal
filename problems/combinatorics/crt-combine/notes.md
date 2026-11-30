### The idea
Everything follows from Bézout: extended Euclid writes \(\gcd(a, m)\) as \(au + mv\). If the gcd is 1, \(u\) is the
inverse. To merge two congruences, write the first as \(x = r_1 + m_1 t\) and solve the second for \(t\), which is one
linear congruence: solvable exactly when the gcd of the moduli divides the difference of the residues.

### Derivation
**Inverse.** \(au + mv = g\). If \(g = 1\), reducing mod \(m\) gives \(au \equiv 1\). If \(g > 1\), every \(ax \bmod m\) is a multiple
of \(g\), never 1: no inverse.

**Two congruences.** \(x \equiv r_1 \pmod{m_1}\), \(x \equiv r_2 \pmod{m_2}\), \(g = \gcd(m_1, m_2)\). Put \(x = r_1 + m_1 t\):

$$m_1 t \equiv r_2 - r_1 \pmod{m_2}.$$

If \(g \nmid r_2 - r_1\) there is no solution. Otherwise divide by \(g\): \(t \equiv \frac{r_2 - r_1}{g}\left(\frac{m_1}{g}\right)^{-1} \pmod{m_2/g}\),
where the inverse exists because \(m_1/g\) and \(m_2/g\) are coprime (it is the \(u\) from Euclid on \(m_1, m_2\)). The
solutions form one class modulo \(\operatorname{lcm}(m_1, m_2) = m_1 m_2/g\). Fold the list one congruence at a time,
reducing \(x\) mod the running lcm.

**Harmonic numbers mod \(p\).** Keep \(H_i = a/b\) as a pair: \(a/b + 1/i = (ai + b)/(bi)\). Then one inverse of \(b\) at the
end: \(O(n)\) multiplications instead of \(n\) exponentiations.

### Sanity checks
- Coprime moduli always have a solution, and the lcm is the product.
- \(x \equiv 1 \pmod 4\), \(x \equiv 3 \pmod 6\): the gcd 2 divides \(3 - 1\), so a solution exists, unique mod 12: 9.
- Mod a prime \(p\), every nonzero \(a\) has an inverse, \(a^{p-2}\) by Fermat.
- Wolstenholme: for a prime \(p \ge 5\), \(H_{p-1} \equiv 0 \pmod{p^2}\), so in particular `harmonic_mod(p - 1, p)` is 0.

### Usual mistakes
- Assuming coprime moduli and multiplying them (the textbook CRT formula), which gives wrong answers or a
  division by a non-invertible number when they share a factor.
- Not reducing negative residues; or returning \(x\) outside \(0..L-1\).
- Reading "no inverse" as an error rather than as `None`, or returning 1 for \(m = 1\).
- Calling `pow(i, p - 2, p)` ten million times.

### Follow-ups an interviewer asks next
- *How many solutions does \(ax \equiv b \pmod m\) have in \(0..m-1\)?* \(g = \gcd(a, m)\) if \(g \mid b\), else none.
- *Inverses of all of \(1..n\) mod \(p\) in \(O(n)\)?* \(\text{inv}(i) = -\lfloor p/i \rfloor \cdot \text{inv}(p \bmod i) \bmod p\).
- *Why is the CRT useful for big binomials?* Compute \(\binom{n}{k}\) modulo each prime power of a composite modulus,
  then combine.
