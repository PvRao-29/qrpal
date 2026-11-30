"""Independent oracle for boosted-stumps: every round's stump by brute force on the residuals (re-partition at each
candidate threshold, SSE from scratch), in exact fractions (inputs read as the decimals they are written as), so the
exact-tie rule (smallest threshold) is applied exactly; the model is kept as an exact list of stumps.
Covers up to 200 rows and 200 rounds."""
from fractions import Fraction as F


def _q(v):
    return F(repr(v)) if isinstance(v, float) else F(v)


def _sse(vals):
    if not vals:
        return F(0)
    m = sum(vals) / len(vals)
    return sum((v - m) ** 2 for v in vals)


def _stump(X, R):
    vs = sorted(set(X))
    best = None
    for a, b in zip(vs, vs[1:]):
        t = (a + b) / 2
        L = [r for x, r in zip(X, R) if x < t]
        Rr = [r for x, r in zip(X, R) if x >= t]
        cost = _sse(L) + _sse(Rr)
        if best is None or cost < best[0]:
            best = (cost, t, sum(L) / len(L), sum(Rr) / len(Rr))
    return best[1:]


def _fit(x, y, rounds, lr):
    X, Y, eta = [_q(v) for v in x], [_q(v) for v in y], _q(lr)
    base = sum(Y) / len(Y)
    stumps = []
    F_ = lambda v: base + sum(eta * (l if v < t else r) for t, l, r in stumps)
    path = [sum((yy - base) ** 2 for yy in Y) / len(Y)]
    for _ in range(rounds):
        if len(set(X)) < 2:
            path.append(path[-1])
            continue
        stumps.append(_stump(X, [yy - F_(xx) for xx, yy in zip(X, Y)]))
        path.append(sum((yy - F_(xx)) ** 2 for xx, yy in zip(X, Y)) / len(Y))
    return F_, path


def boost_predict(x, y, rounds, learning_rate, x_new):
    F_, _ = _fit(x, y, rounds, learning_rate)
    return [float(F_(_q(v))) for v in x_new]


def training_mse_path(x, y, rounds, learning_rate):
    return [float(v) for v in _fit(x, y, rounds, learning_rate)[1]]


def covers(t):
    return len(t["args"][0]) <= 200 and t["args"][2] <= 200
