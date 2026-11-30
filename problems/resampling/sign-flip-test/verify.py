"""Independent oracle for the sign-flip tests.

- n <= 14: brute force over all 2^n sign patterns, each statistic recomputed as an exact Fraction from the
  differences themselves (with their decimal values read as exact decimals), ties decided exactly.
- Larger n: the generating function prod_i (1 + x^{a_i}) of the subset sums (a_i integer cents, or doubled ranks)
  evaluated at x = 2^40 as one big integer (Kronecker substitution: every count is below 2^31, so the 40-bit
  "digits" never carry). The number of subsets with sum <= K is the sum of the low K + 1 digits, read off as
  (P mod 2^(40 (K + 1))) mod (2^40 - 1), since a number is congruent to its digit sum modulo base - 1 and the
  digit sum is below the base. Subsets with sum >= K are the total minus those with sum <= K - 1.
Ranks with ties are computed by grouping the sorted magnitudes. check() tests the reference's symmetry: negating
every difference turns the one-sided p-value p for "large" into the p-value for "small", and
p(d) + p(-d) = 1 + P(sum exactly equal to observed)."""
import itertools
from decimal import Decimal
from fractions import Fraction

W = 40


def _exact(d):
    return Fraction(Decimal(repr(d)))     # 1.25 -> 5/4 exactly; the tests use at most two decimals


def _brute(vals, test):
    """vals: exact magnitudes with signs as given; test(stat_obs, stat) -> bool."""
    obs = sum(vals)
    mags = [abs(v) for v in vals]
    hits = 0
    for signs in itertools.product((1, -1), repeat=len(mags)):
        if test(obs, sum(s * m for s, m in zip(signs, mags))):
            hits += 1
    return Fraction(hits, 2 ** len(mags))


def _poly(vals):
    p = 1
    for a in vals:
        p += p << (W * a)
    return p


def _count_le(p, k):
    if k < 0:
        return 0
    return (p & ((1 << (W * (k + 1))) - 1)) % ((1 << W) - 1)


def sign_flip_p_value(diffs):
    if len(diffs) <= 14:
        return float(_brute([_exact(d) for d in diffs], lambda o, s: s >= o))
    a = [round(abs(d) * 100) for d in diffs]
    neg = sum(x for x, d in zip(a, diffs) if d < 0)
    return _count_le(_poly(a), neg) / 2 ** len(a)


def sign_flip_p_value_two_sided(diffs):
    if len(diffs) <= 14:
        return float(_brute([_exact(d) for d in diffs], lambda o, s: abs(s) >= abs(o)))
    a = [round(abs(d) * 100) for d in diffs]
    tot = sum(a)
    neg = sum(x for x, d in zip(a, diffs) if d < 0)
    lo, hi = min(neg, tot - neg), max(neg, tot - neg)
    p = _poly(a)
    if lo == hi:
        return 1.0
    return (_count_le(p, lo) + 2 ** len(a) - _count_le(p, hi - 1)) / 2 ** len(a)


def _midranks2(mags):
    """Twice the midrank of each magnitude, by grouping equal values in sorted order."""
    order = sorted(set(mags))
    below, out = {}, []
    seen = 0
    for v in order:
        c = mags.count(v)
        below[v] = (2 * seen + c + 1)     # 2 * (seen + (c + 1) / 2)
        seen += c
    return [below[v] for v in mags]


def signed_rank_p_value(diffs):
    nz = [_exact(d) for d in diffs if _exact(d) != 0]
    if not nz:
        return 1.0
    r2 = _midranks2([abs(v) for v in nz])
    w = sum(r for r, v in zip(r2, nz) if v > 0)
    m = len(nz)
    if m <= 14:
        hits = sum(1 for signs in itertools.product((0, 1), repeat=m)
                   if sum(r for r, s in zip(r2, signs) if s) >= w)
        return hits / 2 ** m
    return (2 ** m - _count_le(_poly(r2), w - 1)) / 2 ** m


def check(ref):
    import random
    rng = random.Random(9)
    fails = []
    for trial in range(40):
        n = rng.randint(1, 18)
        d = [round(rng.choice([-1, 1]) * rng.randint(0, 400) / 100, 2) for _ in range(n)]
        p, q = ref["sign_flip_p_value"](d), ref["sign_flip_p_value"]([-x for x in d])
        a = [round(abs(x) * 100) for x in d]
        obs = sum(x if v > 0 else -x for x, v in zip(a, d))
        eq = _count_le(_poly(a), (sum(a) - obs) // 2) - _count_le(_poly(a), (sum(a) - obs) // 2 - 1) if (sum(a) - obs) % 2 == 0 else 0
        if abs(p + q - 1 - eq / 2 ** n) > 1e-12:
            fails.append(f"p(d) + p(-d) = {p + q}, expected 1 + P(tie) = {1 + eq / 2 ** n} for {d}")
        two = ref["sign_flip_p_value_two_sided"](d)
        if two > 1 + 1e-12 or two < min(p, q) - 1e-12:
            fails.append(f"two-sided p-value {two} is out of line with one-sided {p}, {q} for {d}")
    return fails
