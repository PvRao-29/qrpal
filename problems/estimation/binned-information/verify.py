"""Independent oracle for the binned information: the missing-information principle and numerical integration.

The score of a binned observation is the conditional expectation of the full-data score given the bin:
    s_mu(j) = E[Z | bin j] / sigma,   s_sigma(j) = E[Z^2 - 1 | bin j] / sigma,
and the information is I_ab = sum_j p_j s_a(j) s_b(j). The partial moments P(bin), E[Z; bin], E[Z^2; bin] are
integrated with Simpson's rule (20000 steps) from the bin's edge nearest to zero, on the scaled density
exp(-(z^2 - z0^2) / 2), so tail bins far out keep full relative accuracy; the bin that straddles zero (if any) gets
its partial moments from the totals (1, 0, 1) minus the other bins. No derivative of Phi is used anywhere.
check() tests that refining the bins never loses information, and that it approaches 1 / sigma^2."""
import math

N = 20000


def _partial(a, b):
    """(log scale, [M0, M1, M2]) with M_k = integral over (a, b) of z^k phi(z) dz = exp(scale) * M_k, for a bin
    lying on one side of zero (0 <= a < b or a < b <= 0)."""
    if b <= 0:
        s, m = _partial(-b, -a)
        return s, [m[0], -m[1], m[2]]
    z0 = a
    # beyond a + L the scaled density is below e^-45 of its value at a
    hi = min(b, a + (12.0 if a < 1 else 45.0 / a))
    h = (hi - a) / N
    acc = [0.0, 0.0, 0.0]
    for i in range(N + 1):
        z = a + i * h
        w = 1 if i in (0, N) else (4 if i % 2 else 2)
        f = w * math.exp(-0.5 * (z - z0) * (z + z0))
        acc[0] += f
        acc[1] += f * z
        acc[2] += f * z * z
    scale = -0.5 * z0 * z0 - 0.5 * math.log(2 * math.pi)
    return scale, [x * h / 3 for x in acc]


def _bins(cuts, mu, sigma):
    z = [-math.inf] + [(c - mu) / sigma for c in sorted(cuts)] + [math.inf]
    return list(zip(z, z[1:]))


def _moments(cuts, mu, sigma):
    """For every bin: (P, E[Z; bin], E[Z^2 - 1; bin]) as (log scale, values)."""
    bins = _bins(cuts, mu, sigma)
    out, centre = [], None
    for j, (a, b) in enumerate(bins):
        if a < 0 < b:
            centre = j
            out.append(None)
            continue
        s, m = _partial(a, b)
        out.append((s, [m[0], m[1], m[2] - m[0]]))
    if centre is not None:
        tot = [1.0, 0.0, 0.0]
        for r in out:
            if r is not None:
                tot = [t - math.exp(r[0]) * v for t, v in zip(tot, r[1])]
        out[centre] = (0.0, tot)
    return out


def _info(cuts, mu, sigma):
    imm = ims = iss = 0.0
    for s, (p, e1, e2) in _moments(cuts, mu, sigma):
        if p <= 0:
            continue
        # p_j s_a s_b = exp(s) * (e_a / sigma)(e_b / sigma) / p   (the scale factor appears once)
        f = math.exp(s) / (p * sigma * sigma)
        imm += f * e1 * e1
        ims += f * e1 * e2
        iss += f * e2 * e2
    return imm, ims, iss


def binned_information(cuts, mu, sigma):
    return _info(cuts, mu, sigma)[0]


def binned_information_matrix(cuts, mu, sigma):
    imm, ims, iss = _info(cuts, mu, sigma)
    return [[imm, ims], [ims, iss]]


def binned_crb(cuts, mu, sigma, n):
    imm, ims, iss = _info(cuts, mu, sigma)
    known = 1.0 / (n * imm) if imm > 0 else None
    if len(set(cuts)) < 2:
        return [known, None]
    # invert the 2x2 matrix by Gaussian elimination and read off the (mu, mu) entry
    a, b, c, d = imm, ims, ims, iss
    inv_mm = 1.0 / (a - b * c / d)
    return [known, inv_mm / n]


def check(ref):
    fails = []
    base = [-1.0, 0.3, 1.1]
    prev = ref["binned_information"](base, 0.2, 1.0)
    cuts = list(base)
    for extra in (-2.0, 0.0, 0.7, 2.5, -0.5, 1.6):
        cuts = sorted(cuts + [extra])
        cur = ref["binned_information"](cuts, 0.2, 1.0)
        if cur < prev - 1e-12:
            fails.append(f"adding the cut {extra} lowered the information: {prev} -> {cur}")
        prev = cur
    fine = [i / 50 for i in range(-400, 401)]
    for s in (0.5, 2.0):
        got = ref["binned_information"]([s * c for c in fine], 0.0, s)
        if not (0.999 / s ** 2 < got <= 1.0 / s ** 2 + 1e-12):
            fails.append(f"very fine bins should carry almost all of the information 1/sigma^2 = {1 / s ** 2}, got {got}")
    return fails
