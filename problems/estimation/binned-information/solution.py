"""Fisher information of a binned normal observation.

X ~ N(mu, sigma^2) is reported only as the bin it fell in, the bins being cut at c_1 < ... < c_k. With
z_j = (c_j - mu) / sigma (z_0 = -inf, z_{k+1} = +inf), bin j has probability p_j = Phi(z_j) - Phi(z_{j-1}) and
    dp_j/dmu    = -(phi(z_j) - phi(z_{j-1})) / sigma,
    dp_j/dsigma = -(z_j phi(z_j) - z_{j-1} phi(z_{j-1})) / sigma,
with z phi(z) = phi(z) = 0 at infinity. For a categorical observation the information is
    I_ab = sum_j (dp_j/da)(dp_j/db) / p_j.
The Cramer-Rao bound for unbiased estimators of mu from n observations is 1 / (n I_mumu) with sigma known and
[I^-1]_mumu / n = I_sigsig / (n det I) with sigma unknown. One cut gives two bins: the matrix has rank one (a
yes/no answer cannot identify two parameters), so the second bound does not exist.

Numerics. Bin probabilities come from erfc on the side of the tail they are in, so that bins 30 standard
deviations out are still exact to the last digits, and each term is computed as g_a * (g_b / p) so that
phi(z)^2 does not underflow before it is divided by a tiny p.

Time O(k), space O(k).
"""
import math

_R2 = math.sqrt(2.0)
_RPI = math.sqrt(2.0 * math.pi)


def _phi(z):
    return 0.0 if math.isinf(z) else math.exp(-0.5 * z * z) / _RPI


def _zphi(z):
    return 0.0 if math.isinf(z) else z * math.exp(-0.5 * z * z) / _RPI


def _upper(z):            # P(Z > z)
    return 0.5 * math.erfc(z / _R2)


def _prob(a, b):          # P(a < Z <= b), computed in whichever tail the bin sits
    if a >= 0:
        return _upper(a) - _upper(b)
    if b <= 0:
        return _upper(-b) - _upper(-a)
    return 1.0 - _upper(-a) - _upper(b)


def _terms(cuts, mu, sigma):
    z = [-math.inf] + [(c - mu) / sigma for c in sorted(cuts)] + [math.inf]
    out = []
    for a, b in zip(z, z[1:]):
        p = _prob(a, b)
        gm = -(_phi(b) - _phi(a)) / sigma
        gs = -(_zphi(b) - _zphi(a)) / sigma
        out.append((p, gm, gs))
    return out


def _info(cuts, mu, sigma):
    imm = ims = iss = 0.0
    for p, gm, gs in _terms(cuts, mu, sigma):
        if p <= 0:
            continue
        imm += gm * (gm / p)
        ims += gm * (gs / p)
        iss += gs * (gs / p)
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
    det = imm * iss - ims * ims
    return [known, iss / (n * det)]
