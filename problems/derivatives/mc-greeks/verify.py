"""Independent oracle for Monte Carlo Greeks: finite differences in 60-digit decimals, no estimator formulas.

Pathwise: for each sample the discounted payoff is recomputed with the same Z at S +- h (or sigma +- h), h = 1e-30
relative, and the central difference taken (common random numbers in the limit h -> 0). Likelihood ratio: for each
sample the log-density of S_T, written out as a lognormal density in S_T with parameters (S, sigma), is
differentiated numerically in S or sigma at the fixed simulated S_T (central difference, h = 1e-30 relative), and
multiplied by the discounted payoff. Means and standard errors are then taken in decimals. check() tests that
the likelihood-ratio delta is noisier than the pathwise delta near the money, and that both estimators are unbiased
on a stratified sample."""
import math
from decimal import Decimal, Context, localcontext

CTX = Context(prec=60, Emin=-10 ** 6, Emax=10 ** 6)
PI = Decimal("3.141592653589793238462643383279502884197169399375105820974944592")


def _ST(S, T, r, q, sig, z):
    return S * ((r - q - sig * sig / 2) * T + sig * T.sqrt() * z).exp()


def _logf(x, S, T, r, q, sig):
    m = S.ln() + (r - q - sig * sig / 2) * T
    v = sig * sig * T
    return -(x.ln()) - (2 * PI * v).ln() / 2 - (x.ln() - m) ** 2 / (2 * v)


def _per_path(S, K, T, r, q, sigma, normals, greek, method, digital=False):
    S, K, T, r, q, sig = map(Decimal, (S, K, T, r, q, sigma))
    disc = (-r * T).exp()
    pay = (lambda x: Decimal(1) if x > K else Decimal(0)) if digital else (lambda x: max(x - K, Decimal(0)))
    hS, hs = S * Decimal("1e-30"), sig * Decimal("1e-30")
    out = []
    for z in normals:
        z = Decimal(z)
        x = _ST(S, T, r, q, sig, z)
        if method == "pathwise":
            if greek == "delta":
                d = (pay(_ST(S + hS, T, r, q, sig, z)) - pay(_ST(S - hS, T, r, q, sig, z))) / (2 * hS)
            else:
                d = (pay(_ST(S, T, r, q, sig + hs, z)) - pay(_ST(S, T, r, q, sig - hs, z))) / (2 * hs)
            out.append(disc * d)
        else:
            if greek == "delta":
                score = (_logf(x, S + hS, T, r, q, sig) - _logf(x, S - hS, T, r, q, sig)) / (2 * hS)
            else:
                score = (_logf(x, S, T, r, q, sig + hs) - _logf(x, S, T, r, q, sig - hs)) / (2 * hs)
            out.append(disc * pay(x) * score)
    return out


def _mean(xs):
    return sum(xs) / len(xs)


def mc_delta(S, K, T, r, q, sigma, normals, method):
    with localcontext(CTX):
        return float(_mean(_per_path(S, K, T, r, q, sigma, normals, "delta", method)))


def mc_vega(S, K, T, r, q, sigma, normals, method):
    with localcontext(CTX):
        return float(_mean(_per_path(S, K, T, r, q, sigma, normals, "vega", method)))


def mc_stderr(S, K, T, r, q, sigma, normals, greek, method):
    with localcontext(CTX):
        xs = _per_path(S, K, T, r, q, sigma, normals, greek, method)
        m = len(xs)
        mu = _mean(xs)
        return float((sum((x - mu) ** 2 for x in xs) / (m - 1) / m).sqrt())


def digital_delta(S, K, T, r, q, sigma, normals):
    with localcontext(CTX):
        return float(_mean(_per_path(S, K, T, r, q, sigma, normals, "delta", "lr", digital=True)))


def check(ref):
    from statistics import NormalDist
    fails = []
    Z = [NormalDist().inv_cdf((i + 0.5) / 4000) for i in range(4000)]
    a = (100, 100, 1, 0.0, 0.0, 0.2)
    if not ref["mc_stderr"](*a, Z, "delta", "lr") > ref["mc_stderr"](*a, Z, "delta", "pathwise"):
        fails.append("LR delta should be noisier than pathwise delta at the money")
    for meth in ("pathwise", "lr"):
        if abs(ref["mc_delta"](*a, Z, meth) - 0.539827837277029) > 5e-3:
            fails.append(f"{meth} delta biased on a stratified sample")
    return fails
