import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-12}
TWO_PI = 2 * math.pi


def _poly_from_roots(roots):
    """phi coefficients of prod (1 - z / r) = 1 - phi_1 z - ... - phi_p z^p (roots closed under conjugation)."""
    c = [1 + 0j]
    for r in roots:
        nxt = c + [0j]
        for k in range(len(c)):
            nxt[k + 1] -= c[k] / r
        c = nxt
    return [round(-x.real, 6) for x in c[1:]]


def _roots(rng, p, lo, hi):
    out = []
    while len(out) < p:
        mod = rng.uniform(lo, hi)
        if p - len(out) >= 2 and rng.random() < 0.5:
            a = rng.uniform(0, math.pi)
            out += [mod * complex(math.cos(a), math.sin(a)), mod * complex(math.cos(a), -math.sin(a))]
        else:
            out.append(mod * rng.choice([-1, 1]))
    return out


def tests():
    rng = random.Random(8503)
    t = [
        fn("AR(1): stationary variance", "arma11_autocov", 0.5, 0.0, 1.0, 0, expected=4 / 3, **T),
        fn("AR(1): lag 2", "arma11_autocov", 0.5, 0.0, 1.0, 2, expected=1 / 3, **T),
        fn("MA(1): lag 0", "arma11_autocov", 0.0, 0.5, 1.0, 0, expected=1.25, **T),
        fn("MA(1): lag 1", "arma11_autocov", 0.0, 0.5, 1.0, 1, expected=0.5, **T),
        fn("MA(1): nothing at lag 2", "arma11_autocov", 0.0, 0.5, 1.0, 2, expected=0.0, **T),
        fn("Common factor: white noise", "arma11_autocov", 0.5, -0.5, 2.0, 0, expected=4.0, **T),
        fn("ARMA(1,1), lag 1", "arma11_autocov", 0.8, 0.4, 1.5, 1, **T),
        fn("Unit root has no autocovariance", "arma11_autocov", 1.0, 0.3, 1.0, 1, expected=None),
        fn("LRV of white noise", "arma11_long_run_variance", 0.0, 0.0, 3.0, expected=9.0, **T),
        fn("LRV of an AR(1)", "arma11_long_run_variance", 0.5, 0.0, 1.0, expected=4.0, **T),
        fn("LRV of an MA(1)", "arma11_long_run_variance", 0.0, 0.5, 1.0, expected=2.25, **T),
        fn("LRV with a common factor", "arma11_long_run_variance", 0.5, -0.5, 1.0, expected=1.0, **T),
        fn("Over-differenced: LRV zero", "arma11_long_run_variance", 0.3, -1.0, 2.0, expected=0.0, **T),
        fn("Mean-reverting ARMA", "arma11_long_run_variance", -0.6, 0.9, 1.0, **T),
        fn("Explosive", "arma11_long_run_variance", -1.2, 0.0, 1.0, expected=None),
        fn("Persistent with a near-cancelling MA", "arma11_long_run_variance", 0.999, -0.95, 0.1, hidden=True, **T),
        fn("Near a unit root, lag 1000", "arma11_autocov", 0.999999, -0.9, 1.0, 1000, hidden=True, **T),
        fn("Near phi = -1, lag 0", "arma11_autocov", -0.9999999, 0.5, 0.3, 0, hidden=True, **T),
    ]
    for i in range(4):
        phi, theta, sig = round(rng.uniform(-0.97, 0.97), 4), round(rng.uniform(-2, 2), 4), round(rng.uniform(0.1, 3), 3)
        t.append(fn(f"Random ARMA(1,1) LRV #{i + 1}", "arma11_long_run_variance", phi, theta, sig, hidden=True, **T))
        t.append(fn(f"Random ARMA(1,1) autocovariance #{i + 1}", "arma11_autocov", phi, theta, sig, rng.randint(0, 30),
                    hidden=True, **T))

    t += [
        fn("Follow-up: white noise is flat", "arma11_spectral_density", 0.0, 0.0, 1.0, 1.3, expected=1 / TWO_PI, **F),
        fn("Follow-up: AR(1) at frequency 0", "arma11_spectral_density", 0.5, 0.0, 1.0, 0.0, expected=4 / TWO_PI, **F),
        fn("Follow-up: MA(1) at frequency pi", "arma11_spectral_density", 0.0, 0.5, 1.0, math.pi, expected=0.25 / TWO_PI, **F),
        fn("Follow-up: AR(1) at frequency pi", "arma11_spectral_density", 0.5, 0.0, 1.0, math.pi, expected=1 / (2.25 * TWO_PI), **F),
        fn("Follow-up: ARMA(1,1) at a middle frequency", "arma11_spectral_density", 0.7, -0.3, 1.2, 0.8, **F),
        fn("Follow-up: near a unit root, low frequency", "arma11_spectral_density", 0.999999, 0.3, 1.0, 1e-4, hidden=True, **F),
        fn("Follow-up: near phi = -1, frequency near pi", "arma11_spectral_density", -0.9999999, 0.2, 1.0, math.pi - 1e-5,
           hidden=True, **F),
        fn("Follow-up: near theta = -1, low frequency", "arma11_spectral_density", 0.4, -0.99999999, 1.0, 1e-4, hidden=True, **F),
        fn("Follow-up: random frequency", "arma11_spectral_density", round(rng.uniform(-0.9, 0.9), 4),
           round(rng.uniform(-1.5, 1.5), 4), 1.0, round(rng.uniform(0, math.pi), 4), hidden=True, **F),

        fn("Follow-up: general AR(1)", "arma_long_run_variance", [0.5], [], 1.0, expected=4.0, **F),
        fn("Follow-up: general ARMA(1,1)", "arma_long_run_variance", [0.5], [0.5], 1.0, expected=9.0, **F),
        fn("Follow-up: pure MA(2)", "arma_long_run_variance", [], [0.3, 0.2], 1.0, expected=2.25, **F),
        fn("Follow-up: white noise", "arma_long_run_variance", [], [], 2.0, expected=4.0, **F),
        fn("Follow-up: ARMA(2,1)", "arma_long_run_variance", [0.5, 0.3], [0.4], 1.0, expected=49.0, **F),
        fn("Follow-up: AR(2) with a unit root", "arma_long_run_variance", [0.5, 0.5], [], 1.0, expected=None, tag="Follow-up"),
        fn("Follow-up: AR(2) whose coefficients look fine one by one", "arma_long_run_variance", [0.2, 0.9], [0.1], 1.0,
           expected=None, tag="Follow-up"),
        fn("Follow-up: AR(2) with complex roots", "arma_long_run_variance", [-1.5, -0.6], [0.2], 1.0, **F),
        fn("Follow-up: AR(2) with a coefficient above 1", "arma_long_run_variance", [1.2, -0.5], [], 1.0,
           expected=1 / 0.09, **F),
    ]
    for i in range(3):
        p = rng.randint(2, 4)
        phis = _poly_from_roots(_roots(rng, p, 1.15, 3.0))
        thetas = [round(rng.uniform(-0.8, 0.8), 4) for _ in range(rng.randint(0, 3))]
        t.append(fn(f"Follow-up: random stationary ARMA({p},{len(thetas)}) #{i + 1}", "arma_long_run_variance", phis, thetas,
                    round(rng.uniform(0.5, 2), 3), hidden=True, **F))
    for i in range(2):
        p = rng.randint(2, 4)
        roots = _roots(rng, p - 1, 1.2, 3.0) + [rng.choice([-1, 1]) * rng.uniform(0.5, 0.85)]
        t.append(fn(f"Follow-up: random explosive AR({p}) #{i + 1}", "arma_long_run_variance", _poly_from_roots(roots), [0.3], 1.0,
                    hidden=True, expected=None, tag="Follow-up"))
    return t
