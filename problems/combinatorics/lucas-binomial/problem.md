---
title: Binomials Modulo a Prime
difficulty: Medium
order: 22
minutes: 20
tags: lucas theorem, modular arithmetic, binomial coefficients
---
"Return the count modulo \(p\)" is fine when \(n < p\): use factorials and their inverses mod \(p\). It breaks when \(n \ge p\),
because \(n!\) is then divisible by \(p\) and has no inverse. Here \(n\) is up to \(10^{18}\) and \(p\) is a small prime.

```
binom_mod(n: int, k: int, p: int) -> int    # C(n, k) mod p, in 0..p-1
row_nonzero(n: int, p: int) -> int          # how many of C(n, 0), ..., C(n, n) are not divisible by p
```

### Example
```
binom_mod(10, 3, 7)              -> 1        # 120 = 17 x 7 + 1
binom_mod(1000, 500, 13)         -> 0
binom_mod(10**18, 10**9, 2)      -> 0        # odd only if every 1-bit of k is also a 1-bit of n
row_nonzero(10, 2)               -> 4        # row 10 of Pascal's triangle has 4 odd entries
row_nonzero(100, 3)              -> 12
```

### Follow-up: how many factors of p?
Return the exponent of \(p\) in \(C(n, k)\) (the largest \(e\) with \(p^e \mid C(n, k)\)), or `None` when \(k < 0\) or \(k > n\) (the
coefficient is 0).

```
binom_valuation(n: int, k: int, p: int) -> int | None
```

```
binom_valuation(10, 3, 2)     -> 3       # 120 = 2^3 x 15
binom_valuation(100, 50, 5)   -> 0
binom_valuation(100, 50, 3)   -> 4
```

### Constraints
- \(0 \le n \le 10^{18}\), any integer \(k\) (0 when \(k < 0\) or \(k > n\)).
- `binom_mod`, `row_nonzero`: \(p\) prime, \(2 \le p \le 10^5\). `binom_valuation`: \(p\) prime, \(2 \le p \le 10^9\).
- \(C(10^{18}, k)\) cannot be formed as an integer for large \(k\), and a product of \(k\) terms is too slow.

### What the interviewer is probing
- Do you know why the usual "factorials and inverses mod \(p\)" fails once \(n \ge p\), and what replaces it?
- Can you prove Lucas' theorem from \((1 + x)^p \equiv 1 + x^p \pmod p\)?
- Can you count the entries of a row that survive mod \(p\), and the power of \(p\) in a binomial, from base-\(p\) digits?
