"""Independent oracle for rk4-euler.

- Linear systems (the oscillator, and Euler/RK4 on it): one step is multiplication by a fixed matrix, I + hA for
  Euler and I + hA + (hA)^2/2 + (hA)^3/6 + (hA)^4/24 for RK4 (the method's stability polynomial). The final state is
  that matrix to the power `steps`, by repeated squaring in exact fractions.
- Everything else: a generic explicit Runge-Kutta driver reading a Butcher tableau (Euler: one stage; RK4: the
  classical tableau), in 50-digit decimals, with cos evaluated by its Taylor series.
- backward_euler_decay: each implicit step y = y_k + h f(t_{k+1}, y) is solved by bisection in decimals, not by
  the closed-form update.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Fr

PI = D("3.14159265358979323846264338327950288419716939937510582097494459")


def _cos(x):
    x = x % (2 * PI)
    term, s, k = D(1), D(1), 0
    while abs(term) > D("1e-55"):
        k += 2
        term = -term * x * x / (k * (k - 1))
        s += term
    return s


def _f(system, p):
    p = [D(v) for v in p]
    if system == "decay":
        return lambda t, y: [-p[0] * (y[0] - _cos(t))]
    if system == "logistic":
        return lambda t, y: [p[0] * y[0] * (1 - y[0] / p[1])]
    if system == "oscillator":
        return lambda t, y: [y[1], -p[0] * p[0] * y[0]]
    a, b, g, d = p
    return lambda t, y: [a * y[0] - b * y[0] * y[1], d * y[0] * y[1] - g * y[1]]


EULER = ([D(0)], [[]], [D(1)])
RK4 = ([D(0), D("0.5"), D("0.5"), D(1)],
       [[], [D("0.5")], [D(0), D("0.5")], [D(0), D(0), D(1)]],
       [D(1) / 6, D(1) / 3, D(1) / 3, D(1) / 6])


def _explicit(tableau, system, params, y0, t1, steps):
    c, A, b = tableau
    with localcontext() as ctx:
        ctx.prec = 50
        f = _f(system, params)
        y = [D(v) for v in y0]
        h = D(t1) / steps
        for k in range(steps):
            t = k * h
            ks = []
            for i in range(len(c)):
                yi = [yy + h * sum(A[i][j] * ks[j][m] for j in range(i)) for m, yy in enumerate(y)]
                ks.append(f(t + c[i] * h, yi))
            y = [yy + h * sum(b[i] * ks[i][m] for i in range(len(b))) for m, yy in enumerate(y)]
        return [float(v) for v in y]


def _matmul(X, Y):
    return [[sum(X[i][k] * Y[k][j] for k in range(2)) for j in range(2)] for i in range(2)]


def _linear(order, params, y0, t1, steps):
    h = Fr(t1) / steps
    w2 = Fr(params[0]) ** 2
    A = [[Fr(0), Fr(1)], [-w2, Fr(0)]]
    I = [[Fr(1), Fr(0)], [Fr(0), Fr(1)]]
    hA = [[h * a for a in row] for row in A]
    if order == 1:
        S = [[I[i][j] + hA[i][j] for j in range(2)] for i in range(2)]
    else:
        P, S, fact = I, [row[:] for row in I], 1
        for k in range(1, 5):
            P = _matmul(P, hA)
            fact *= k
            S = [[S[i][j] + P[i][j] / fact for j in range(2)] for i in range(2)]
    R, n = I, steps
    while n:
        if n & 1:
            R = _matmul(R, S)
        S = _matmul(S, S)
        n >>= 1
    y = [Fr(v) for v in y0]
    return [float(R[0][0] * y[0] + R[0][1] * y[1]), float(R[1][0] * y[0] + R[1][1] * y[1])]


def euler(system, params, y0, t1, steps):
    if system == "oscillator":
        return _linear(1, params, y0, t1, steps)
    return _explicit(EULER, system, params, y0, t1, steps)


def rk4(system, params, y0, t1, steps):
    if system == "oscillator":
        return _linear(4, params, y0, t1, steps)
    return _explicit(RK4, system, params, y0, t1, steps)


def backward_euler_decay(lam, y0, t1, steps):
    with localcontext() as ctx:
        ctx.prec = 50
        L, y, h = D(lam), D(y0), D(t1) / steps
        for k in range(steps):
            t = (k + 1) * h
            g = lambda z: z - y + h * L * (z - _cos(t))         # increasing in z
            lo, hi = D(-10) - abs(y), D(10) + abs(y)
            for _ in range(190):
                mid = (lo + hi) / 2
                if g(mid) > 0:
                    hi = mid
                else:
                    lo = mid
            y = (lo + hi) / 2
        return float(y)


def check(ref):
    """Convergence orders against exact solutions: halving h cuts Euler's error by ~2 and RK4's by ~16 on the
    oscillator (exact: cos t, -sin t) and the logistic equation (exact: K / (1 + (K / y0 - 1) e^{-rt}))."""
    import math
    fails = []
    exact_osc = [math.cos(3.0), -math.sin(3.0)]
    exact_log = 10 / (1 + 9 * math.exp(-1.5 * 4.0))
    for name, order in (("euler", 1), ("rk4", 4)):
        e = []
        for n in (40, 80):
            y = ref[name]("oscillator", [1.0], [1.0, 0.0], 3.0, n)
            z = ref[name]("logistic", [1.5, 10.0], [1.0], 4.0, n)
            e.append((math.hypot(y[0] - exact_osc[0], y[1] - exact_osc[1]), abs(z[0] - exact_log)))
        for k in range(2):
            ratio = e[0][k] / e[1][k]
            if not 2 ** order * 0.7 < ratio < 2 ** order * 1.4:
                fails.append(f"{name}: halving h divides the error by {ratio:.2f}, expected about {2 ** order}")
    return fails
