import math
import random
from fractions import Fraction
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up"}


def _leader_follower(rng, n, follow=0.6, symbols=3):
    """x iid; y copies the previous x with probability follow, else draws a fresh symbol."""
    x = [rng.randrange(symbols) for _ in range(n)]
    y = [rng.randrange(symbols)]
    for t in range(1, n):
        y.append(x[t - 1] if rng.random() < follow else rng.randrange(symbols))
    return x, y


def _var_signs(rng, n, A):
    """signs of a simulated bivariate VAR(1) with unit noise: discretised returns."""
    zx = zy = 0.0
    xs, ys = [], []
    for _ in range(n + 50):
        zx, zy = A[0][0] * zx + A[0][1] * zy + rng.gauss(0, 1), A[1][0] * zx + A[1][1] * zy + rng.gauss(0, 1)
        xs.append(1 if zx > 0 else 0)
        ys.append(1 if zy > 0 else 0)
    return xs[50:], ys[50:]


def _markov(rng, n, stay):
    s, out = 0, []
    for _ in range(n):
        out.append(s)
        if rng.random() > stay:
            s = 1 - s
    return out


def _gauss_pinned():
    # X' = 0.5 X + u, Y' = 0.8 X + e, Q = I: S_xx = 4/3, S_xy = 8/15, S_yy = 139/75, so
    # Var(X | Y) = det S / S_yy = (492/225) / (139/75) and TE = 1/2 log2(1 + 0.64 Var(X | Y))
    v = Fraction(492, 225) / Fraction(139, 75)
    return 0.5 * math.log2(1 + 0.64 * float(v))


def tests():
    rng = random.Random(3510)
    X4, Y4 = [0, 1, 1, 0], [0, 0, 1, 1]          # y_{t+1} = x_t
    t = [
        # samples (y+, y, x): (0,0,0), (1,0,1), (1,1,1); given y = 0 the next value is a coin flip that x settles
        fn("A four-step copy", "transfer_entropy", X4, Y4, 1, 1, expected=2 / 3, **T),
        fn("A constant source", "transfer_entropy", [1, 1, 1, 1, 1, 1], [0, 1, 0, 1, 1, 0], 1, 1, expected=0.0, **T),
        fn("A series and itself", "transfer_entropy", [0, 1, 1, 0, 1, 0, 0, 1], [0, 1, 1, 0, 1, 0, 0, 1], 1, 1,
           expected=0.0, **T),
        fn("Too short for the history", "transfer_entropy", [0, 1], [1, 0], 2, 1, expected=None),
        fn("Two steps of target history", "transfer_entropy", [0, 1, 1, 0, 1, 0, 0, 1, 1, 1],
           [1, 0, 1, 1, 0, 1, 0, 0, 1, 1], 2, 1, **T),
        fn("Two steps of source history", "transfer_entropy", [0, 1, 1, 0, 1, 0, 0, 1, 1, 1],
           [1, 0, 1, 1, 0, 1, 0, 0, 1, 1], 1, 2, **T),
        fn("Symbols other than 0 and 1", "transfer_entropy", [5, -1, 5, 2, 2, -1, 5, 2], [0, 5, -1, 5, 2, 2, -1, 5],
           1, 1, **T),
        fn("Lead-lag of the four-step copy", "lead_lag", X4, Y4, 1, **T),
        fn("Lead-lag of a series with itself", "lead_lag", [0, 1, 1, 0, 1, 0], [0, 1, 1, 0, 1, 0], 1, expected=0.0,
           **T),
    ]
    x, y = _leader_follower(rng, 3000)
    t += [
        fn("Leader and follower, 3000 steps: x -> y", "transfer_entropy", x, y, 1, 1, hidden=True, **T),
        fn("Leader and follower, 3000 steps: y -> x", "transfer_entropy", y, x, 1, 1, hidden=True, **T),
        fn("Leader and follower, history 2 and 2", "transfer_entropy", x, y, 2, 2, hidden=True, **T),
        fn("Leader and follower: lead-lag", "lead_lag", x, y, 1, hidden=True, **T),
    ]
    xs, ys = _var_signs(rng, 2000, [[0.3, 0.0], [0.5, 0.2]])
    a, b = _markov(rng, 1500, 0.8), _markov(rng, 1500, 0.7)
    t += [
        fn("Signs of a VAR in which x leads y", "transfer_entropy", xs, ys, 1, 1, hidden=True, **T),
        fn("Signs of a VAR: lead-lag with history 2", "lead_lag", xs, ys, 2, hidden=True, **T),
        fn("Two independent Markov chains", "transfer_entropy", a, b, 1, 1, hidden=True, **T),
        fn("Two independent Markov chains, history 3", "transfer_entropy", a, b, 3, 3, hidden=True, **T),
    ]
    I2 = [[1.0, 0.0], [0.0, 1.0]]
    t += [
        fn("Follow-up: x drives y, nothing comes back", "gaussian_transfer_entropy", [[0.5, 0.0], [0.8, 0.0]], I2,
           expected=[_gauss_pinned(), 0.0], **F, **T),
        fn("Follow-up: no coupling", "gaussian_transfer_entropy", [[0.5, 0.0], [0.0, -0.3]], I2, expected=[0.0, 0.0],
           **F, **T),
        fn("Follow-up: correlated noise but no coupling", "gaussian_transfer_entropy", [[0.5, 0.0], [0.0, 0.4]],
           [[1.0, 0.8], [0.8, 1.0]], expected=[0.0, 0.0], **F, **T),
        fn("Follow-up: feedback both ways", "gaussian_transfer_entropy", [[0.3, 0.4], [-0.5, 0.6]],
           [[1.0, 0.5], [0.5, 2.0]], **F, **T),
        fn("Follow-up: a very weak link", "gaussian_transfer_entropy", [[0.9, 0.0], [0.001, 0.9]], I2, hidden=True,
           **F, **T),
        fn("Follow-up: close to a unit root", "gaussian_transfer_entropy", [[0.97, 0.01], [0.2, 0.5]],
           [[0.5, -0.1], [-0.1, 1.5]], hidden=True, **F, **T),
    ]
    for i in range(3):
        while True:
            A = [[round(rng.uniform(-0.8, 0.8), 3) for _ in range(2)] for _ in range(2)]
            tr, det = A[0][0] + A[1][1], A[0][0] * A[1][1] - A[0][1] * A[1][0]
            disc = tr * tr - 4 * det
            rad = max(abs((tr + s * math.sqrt(disc)) / 2) for s in (1, -1)) if disc >= 0 else math.sqrt(det)
            if rad < 0.95:
                break
        q11, q22 = round(rng.uniform(0.2, 2), 3), round(rng.uniform(0.2, 2), 3)
        q12 = round(rng.uniform(-0.9, 0.9) * math.sqrt(q11 * q22), 3)
        t.append(fn(f"Follow-up: random stable VAR #{i + 1}", "gaussian_transfer_entropy", A,
                    [[q11, q12], [q12, q22]], hidden=True, **F, **T))
    return t
