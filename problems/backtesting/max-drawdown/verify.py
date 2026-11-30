"""Independent oracle for max-drawdown: brute force over every (peak, trough) pair on an exactly compounded equity
curve (inputs read as the decimals they are written as), the O(n^2) method the problem rules out at scale; the
underwater runs from exact comparisons with the maximum of everything before. Longer series (beyond 400 periods)
fall back to a single pass with a running peak, still in exact arithmetic (the brute force checks the single-pass
logic on the shorter series; the long ones then check the reference's floating-point accumulation)."""
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _curve(returns):
    e, out = F(1), [F(1)]
    for r in returns:
        e *= 1 + _q(r)
        out.append(e)
    return out


def max_drawdown(returns):
    E = _curve(returns)
    if len(E) > 401:
        peak, worst = E[0], F(0)
        for e in E:
            peak = max(peak, e)
            worst = max(worst, 1 - e / peak)
        return float(worst)
    worst = F(0)
    for s in range(len(E)):
        for t in range(s + 1, len(E)):
            worst = max(worst, 1 - E[t] / E[s])
    return float(worst)


def longest_underwater(returns):
    E = _curve(returns)
    best = run = 0
    peak = E[0]
    for t in range(1, len(E)):
        under = E[t] < peak
        peak = max(peak, E[t])
        if under:
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best


def drawdown_pnl(pnl):
    C = [F(0)]
    for x in pnl:
        C.append(C[-1] + _q(x))
    worst = F(0)
    if len(C) > 401:
        peak = C[0]
        for c in C:
            peak = max(peak, c)
            worst = max(worst, peak - c)
        return float(worst)
    for s in range(len(C)):
        for t in range(s + 1, len(C)):
            worst = max(worst, C[s] - C[t])
    return float(worst)



def covers(t):
    return len(t["args"][0]) <= 3000      # exact compounding of longer series grows without bound
