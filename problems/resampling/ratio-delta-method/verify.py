"""Independent oracle for the delta method of a ratio.

The oracle never uses the closed-form derivatives. It treats g(a, b) = a / b as a black box and takes its gradient
and Hessian by central finite differences in exact rational arithmetic (fractions.Fraction, step 1e-30, so the
truncation error is ~1e-60), then forms grad' Sigma grad / n and (1/2) tr(H Sigma) / n exactly. The data version
computes the plug-in moments exactly as Fractions (the float inputs are exact binary fractions) and feeds them to
the same black box, so it shares neither the residual form nor any floating-point summation with solution.py.

check() tests the asymptotic claims themselves on a three-point distribution of (X, Y): the exact law of
R-hat = sum x / sum y over all compositions of n days, at n = 200 and 400, extrapolated (Richardson) to n -> oo:
n Var(R-hat) must approach n ratio_se^2 and n (E R-hat - R) must approach n ratio_bias."""
import math
from fractions import Fraction

H = Fraction(1, 10 ** 30)


def _g(a, b):
    return a / b


def _grad_hess(a, b):
    ga = (_g(a + H, b) - _g(a - H, b)) / (2 * H)
    gb = (_g(a, b + H) - _g(a, b - H)) / (2 * H)
    f0 = _g(a, b)
    haa = (_g(a + H, b) - 2 * f0 + _g(a - H, b)) / (H * H)
    hbb = (_g(a, b + H) - 2 * f0 + _g(a, b - H)) / (H * H)
    hab = (_g(a + H, b + H) - _g(a + H, b - H) - _g(a - H, b + H) + _g(a - H, b - H)) / (4 * H * H)
    return (ga, gb), ((haa, hab), (hab, hbb))


def _sqrt(q):
    return math.sqrt(max(float(q), 0.0))


def _moments_se(mx, my, vx, vy, cxy, n):
    (ga, gb), _ = _grad_hess(mx, my)
    return _sqrt((ga * ga * vx + 2 * ga * gb * cxy + gb * gb * vy) / n)


def ratio_se(mx, my, vx, vy, cxy, n):
    if my == 0:
        return None
    return _moments_se(*(Fraction(v) for v in (mx, my, vx, vy, cxy)), n)


def ratio_se_from_data(xs, ys):
    n = len(xs)
    X, Y = [Fraction(v) for v in xs], [Fraction(v) for v in ys]
    if n < 2 or sum(Y) == 0:
        return None
    mx, my = sum(X) / n, sum(Y) / n
    vx = sum((x - mx) ** 2 for x in X) / n
    vy = sum((y - my) ** 2 for y in Y) / n
    cxy = sum((x - mx) * (y - my) for x, y in zip(X, Y)) / n
    return _moments_se(mx, my, vx, vy, cxy, n)


def ratio_bias(mx, my, vx, vy, cxy, n):
    if my == 0:
        return None
    mx, my, vx, vy, cxy = (Fraction(v) for v in (mx, my, vx, vy, cxy))
    _, ((haa, hab), (_, hbb)) = _grad_hess(mx, my)
    return float((haa * vx + 2 * hab * cxy + hbb * vy) / (2 * n))


def _exact_law(points, probs, n):
    """E[R-hat] and Var(R-hat) over every composition (c1, c2, c3) of n days, multinomial weights in log space."""
    (x1, y1), (x2, y2), (x3, y3) = points
    lp = [math.log(p) for p in probs]
    lf = [math.lgamma(k + 1) for k in range(n + 1)]
    m1 = m2 = 0.0
    for c1 in range(n + 1):
        for c2 in range(n + 1 - c1):
            c3 = n - c1 - c2
            w = math.exp(lf[n] - lf[c1] - lf[c2] - lf[c3] + c1 * lp[0] + c2 * lp[1] + c3 * lp[2])
            r = (c1 * x1 + c2 * x2 + c3 * x3) / (c1 * y1 + c2 * y2 + c3 * y3)
            m1 += w * r
            m2 += w * r * r
    return m1, m2 - m1 * m1


def check(ref):
    fails = []
    for points, probs in (([(1.0, 2.0), (3.0, 1.0), (0.0, 3.0)], [0.3, 0.3, 0.4]),
                          ([(2.0, 1.0), (-1.0, 2.0), (4.0, 4.0)], [0.5, 0.25, 0.25])):
        mx = sum(p * x for (x, _), p in zip(points, probs))
        my = sum(p * y for (_, y), p in zip(points, probs))
        vx = sum(p * (x - mx) ** 2 for (x, _), p in zip(points, probs))
        vy = sum(p * (y - my) ** 2 for (_, y), p in zip(points, probs))
        cxy = sum(p * (x - mx) * (y - my) for (x, y), p in zip(points, probs))
        r = mx / my
        lim_var = ref["ratio_se"](mx, my, vx, vy, cxy, 1) ** 2
        lim_bias = ref["ratio_bias"](mx, my, vx, vy, cxy, 1)
        e200, v200 = _exact_law(points, probs, 200)
        e400, v400 = _exact_law(points, probs, 400)
        var_extrap = 2 * 400 * v400 - 200 * v200
        bias_extrap = 2 * 400 * (e400 - r) - 200 * (e200 - r)
        if not math.isclose(var_extrap, lim_var, rel_tol=2e-3):
            fails.append(f"n Var(R-hat) extrapolates to {var_extrap}, ratio_se gives {lim_var} ({points})")
        if not math.isclose(bias_extrap, lim_bias, rel_tol=2e-2, abs_tol=1e-4):
            fails.append(f"n (E R-hat - R) extrapolates to {bias_extrap}, ratio_bias gives {lim_bias} ({points})")
    return fails
