"""Independent oracle for proper scoring rules, in 50-digit decimals.

- expected_log_loss, expected_brier: enumerate the outcomes j, score the report against each one literally
  (-ln q_j; sum_k (q_k - [k = j])^2), and average with weights p_j.
- misreport_penalty: the expected score of q minus the expected score of p, both by that enumeration. The
  difference is taken at 50 digits, so the cancellation that would ruin it in doubles does no harm; no KL formula
  and no squared-distance formula is used.
- log_loss_decomposition: the log loss as the plain average of per-observation losses; the three components by
  their definitions, with the groups found by sorting the forecasts and scanning runs of equal values, and each
  Bernoulli divergence written as a cross-entropy minus an entropy. The identity LL = REL - RES + UNC is not used.

check() tests properties on the reference: penalties are >= 0 and 0 only for q = p (strict propriety), the log
penalty equals the expected log loss difference, honest reports beat random ones under both rules, and the
decomposition identity holds with zero reliability for calibrated groups and zero resolution for a constant
forecast.
"""
import math
from decimal import Decimal as D, getcontext

getcontext().prec = 50


def _exp_log(p, q):
    tot = D(0)
    for pj, qj in zip(p, q):
        pj, qj = D(pj), D(qj)
        if pj == 0:
            continue
        if qj <= 0:
            return None
        tot += pj * -(qj.ln())
    return tot


def _exp_brier(p, q):
    Q = [D(v) for v in q]
    tot = D(0)
    for j, pj in enumerate(p):
        score = sum((qk - (1 if k == j else 0)) ** 2 for k, qk in enumerate(Q))
        tot += D(pj) * score
    return tot


def expected_log_loss(p, q):
    v = _exp_log(p, q)
    return None if v is None else float(v)


def expected_brier(p, q):
    return float(_exp_brier(p, q))


def misreport_penalty(p, q, rule):
    if rule == "brier":
        return float(_exp_brier(p, q) - _exp_brier(p, p))
    a = _exp_log(p, q)
    return None if a is None else float(a - _exp_log(p, p))


def _ce(a, f):
    """cross-entropy of Bernoulli(a) against Bernoulli(f), decimals; None if infinite."""
    tot = D(0)
    for x, y in ((a, f), (1 - a, 1 - f)):
        if x > 0:
            if y <= 0:
                return None
            tot -= x * y.ln()
    return tot


def log_loss_decomposition(forecasts, outcomes):
    n = len(forecasts)
    ll = D(0)
    for f, o in zip(forecasts, outcomes):
        p = D(f) if o == 1 else 1 - D(f)
        if p <= 0:
            return None
        ll -= p.ln()
    ll /= n
    pairs = sorted(zip(forecasts, outcomes))
    obar = D(sum(outcomes)) / n
    rel = res = D(0)
    i = 0
    while i < n:
        j = i
        while j < n and pairs[j][0] == pairs[i][0]:
            j += 1
        w = D(j - i) / n
        ok = D(sum(o for _, o in pairs[i:j])) / (j - i)
        h = _ce(ok, ok)
        rel += w * (_ce(ok, D(pairs[i][0])) - h)
        res += w * (_ce(ok, obar) - h)
        i = j
    return [float(ll), float(rel), float(res), float(_ce(obar, obar))]


def check(ref):
    import random
    rng = random.Random(17)
    fails = []
    pen, el, eb = ref["misreport_penalty"], ref["expected_log_loss"], ref["expected_brier"]
    for _ in range(200):
        m = rng.randint(2, 6)
        p = [rng.random() for _ in range(m)]
        p = [v / sum(p) for v in p]
        q = [rng.random() + 1e-3 for _ in range(m)]
        q = [v / sum(q) for v in q]
        for rule in ("log", "brier"):
            if pen(p, q, rule) <= 0:
                fails.append(f"penalty for a dishonest report is not positive ({rule})")
            if abs(pen(p, p, rule)) > 1e-15:
                fails.append(f"penalty for the honest report is not 0 ({rule})")
        if not math.isclose(pen(p, q, "log"), el(p, q) - el(p, p), rel_tol=1e-9, abs_tol=1e-12):
            fails.append("log penalty is not the difference of expected log losses")
        if not math.isclose(pen(p, q, "brier"), eb(p, q) - eb(p, p), rel_tol=1e-9, abs_tol=1e-12):
            fails.append("Brier penalty is not the difference of expected Brier scores")
    dec = ref["log_loss_decomposition"]
    for _ in range(50):
        vals = [rng.choice([0.1, 0.25, 0.5, 0.6, 0.9]) for _ in range(rng.randint(5, 60))]
        outs = [int(rng.random() < 0.6) for _ in vals]
        r = dec(vals, outs)
        ll = -sum(math.log(f if o else 1 - f) for f, o in zip(vals, outs)) / len(vals)
        if not math.isclose(r[0], ll, rel_tol=1e-9, abs_tol=1e-12) or not math.isclose(
                r[0], r[1] - r[2] + r[3], rel_tol=1e-9, abs_tol=1e-12):
            fails.append(f"decomposition identity fails: {r} vs log loss {ll}")
        c = dec([0.3] * len(outs), outs)
        if abs(c[2]) > 1e-15:
            fails.append("a constant forecast has nonzero resolution")
    cal = dec([0.25] * 4 + [0.75] * 4, [1, 0, 0, 0, 1, 1, 1, 0])
    if abs(cal[1]) > 1e-15:
        fails.append("calibrated groups have nonzero reliability")
    return fails
