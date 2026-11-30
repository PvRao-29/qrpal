"""Log loss as a strictly proper scoring rule, in nats.

Expected log loss of reporting q when outcomes follow p: L(p, q) = -sum_j p_j ln q_j (the cross-entropy). Then
    L(p, q) - L(p, p) = sum_j p_j ln(p_j / q_j) = D(p || q) >= 0, with equality iff q = p:
honest reporting is the unique best report, and the penalty for misreporting is the KL divergence.

Brier score of q when outcome j occurs: sum_k (q_k - [k = j])^2. Its expectation is sum q_k^2 - 2 sum p_k q_k + 1,
and the penalty for reporting q is sum_k (q_k - p_k)^2: also strictly proper, but a quadratic penalty, bounded,
while the log penalty is unbounded as q_j -> 0 with p_j > 0.

Both penalties are computed directly, not as differences of expected scores. For a report close to p even
sum p ln(p/q) cancels (its terms are first order in q - p, the sum is second order), so each log term with
u = (q - p)/p small is written as p (u - log1p(u)) - (q - p): the first part is second order and computed by a
series, and the (q - p) parts cancel exactly in fsum when both vectors sum to 1.

Follow-up: group binary forecasts by value; with w_k the share of forecasts equal to f_k, o_k the frequency of
outcome 1 in that group and o the overall frequency, the average log loss splits exactly as
    LL = sum_k w_k D(o_k || f_k) - sum_k w_k D(o_k || o) + H(o)        (reliability - resolution + uncertainty),
because the cross-entropy is linear in its first argument.

Time O(m) for Part 1, O(N) for the decomposition (a dict of groups); space O(m), O(groups).
"""
import math


def expected_log_loss(p, q):
    terms = []
    for pj, qj in zip(p, q):
        if pj == 0:
            continue
        if qj <= 0:
            return None
        terms.append(-pj * math.log(qj))
    return math.fsum(terms)


def expected_brier(p, q):
    return math.fsum(qk * qk - 2 * pk * qk for pk, qk in zip(p, q)) + 1.0


def _phi(u):
    """u - log(1 + u) >= 0, accurate for small |u| (series) as well as large."""
    if abs(u) < 1e-3:
        return math.fsum((-1) ** k * u ** k / k for k in range(2, 10))
    return u - math.log1p(u)


def misreport_penalty(p, q, rule):
    if rule == "brier":
        return math.fsum((qk - pk) ** 2 for pk, qk in zip(p, q))
    terms = []
    for pj, qj in zip(p, q):
        if pj == 0:
            continue
        if qj <= 0:
            return None
        u = (qj - pj) / pj
        if abs(u) <= 0.5:
            # p ln(p/q) = p phi(u) - (q - p): the first part is second order, the second cancels exactly
            # against the other outcomes' (q - p) when both vectors sum to 1
            terms.append(pj * _phi(u))
            terms.append(-(qj - pj))
        else:
            terms.append(pj * math.log(pj / qj))
    return math.fsum(terms)


def _kl_bern(a, f):
    """D(Bernoulli(a) || Bernoulli(f)) in nats; None if infinite."""
    out = 0.0
    for x, y in ((a, f), (1 - a, 1 - f)):
        if x > 0:
            if y <= 0:
                return None
            out += x * math.log(x / y)
    return out


def _h(a):
    return -math.fsum(x * math.log(x) for x in (a, 1 - a) if x > 0)


def log_loss_decomposition(forecasts, outcomes):
    n = len(forecasts)
    groups = {}
    for f, o in zip(forecasts, outcomes):
        c = groups.setdefault(f, [0, 0])
        c[0] += 1
        c[1] += o
    obar = sum(outcomes) / n
    rel, res = [], []
    for f, (nk, ones) in groups.items():
        ok = ones / nk
        d = _kl_bern(ok, f)
        if d is None:
            return None
        rel.append(nk / n * d)
        res.append(nk / n * _kl_bern(ok, obar))
    rel, res, unc = math.fsum(rel), math.fsum(res), _h(obar)
    return [rel - res + unc, rel, res, unc]
