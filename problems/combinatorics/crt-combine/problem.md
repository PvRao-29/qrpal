---
title: Combining Congruences
difficulty: Easy
order: 6
minutes: 15
tags: chinese remainder theorem, modular inverse, modular arithmetic
---
Two schedules repeat with periods 4 and 6. One event happens at times \(\equiv 1 \pmod 4\), the other at times
\(\equiv 3 \pmod 6\). When do they coincide, and does the pattern ever line up at all if the second one were at
\(\equiv 2 \pmod 6\)? Questions like this (and every "mod a prime" answer in this topic) rest on two tools.

**Inverse.** Return the \(x\) in \(0, \dots, m - 1\) with \(a x \equiv 1 \pmod m\), or `None` if there is none.

```
mod_inverse(a: int, m: int) -> int | None
```

**Combining.** Return `[x, L]` where \(L\) is the least common multiple of the moduli and \(x\) is the unique number in
\(0, \dots, L - 1\) with \(x \equiv\) `residues[i]` \(\pmod{\text{moduli}[i]}\) for every \(i\); return `None` if the congruences
contradict each other. The moduli need **not** be pairwise coprime.

```
crt(residues: list, moduli: list) -> list | None
```

### Example
```
mod_inverse(3, 7)                 -> 5        # 15 = 2 x 7 + 1
mod_inverse(-3, 7)                -> 2
mod_inverse(4, 6)                 -> None     # 4x is always even
crt([2, 3, 2], [3, 5, 7])         -> [23, 105]
crt([1, 3], [4, 6])               -> [9, 12]
crt([1, 2], [4, 6])               -> None     # odd and even at once
crt([], [])                       -> [0, 1]   # no condition: every integer works
```

### Follow-up: harmonic numbers mod a prime
Return \(H_n = 1 + \tfrac12 + \dots + \tfrac1n\) reduced modulo the prime \(p\) (each \(\tfrac1i\) means the inverse of \(i\) mod \(p\)).

```
harmonic_mod(n: int, p: int) -> int
```

```
harmonic_mod(3, 7)  -> 3      # 1 + 4 + 5 = 10
```

### Constraints
- `mod_inverse`: \(|a| \le 10^{18}\), \(1 \le m \le 10^{18}\). Modulo 1 every number is congruent to 0, which is also
  \(\equiv 1\): return 0.
- `crt`: up to 50 congruences, \(1 \le\) `moduli[i]` \(\le 10^{18}\), residues are any integers (negative or larger than
  their modulus, to be read mod that modulus). The lcm can have hundreds of digits; Python integers are exact.
- `harmonic_mod`: \(p\) is a prime with \(10^8 < p < 2^{31}\), \(1 \le n \le 10^7\) (so \(n < p\)). One modular inverse per term
  is too slow at \(10^7\) terms: find a way with a single inverse.
- Do not search over candidate \(x\): the lcm is astronomically large.

### What the interviewer is probing
- Do you know extended Euclid and why it produces an inverse exactly when \(\gcd(a, m) = 1\)?
- Can you merge two congruences with a common factor in their moduli, and state the condition for a solution?
- Do you keep numbers reduced (residues negative, or larger than the modulus) and handle the empty and trivial
  cases?
