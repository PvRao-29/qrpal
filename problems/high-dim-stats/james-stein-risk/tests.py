import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}

# ---- values pinned from closed forms that use no Poisson mixture and no incomplete gamma series
# p = 4: E[1/S] = (1 - e^{-lam/2}) / lam for a noncentral chi2_4(lam), so R = 4 - 4 (1 - e^{-lam/2}) / lam.
def _risk_p4(lam):
    return 4 - 4 * (1 - math.exp(-lam / 2)) / lam


# positive part at theta = 0: R+ = 2 - E[(S - 2c + c^2/S) 1{S < c}], S ~ chi2_p, c = p - 2, and for a central
# chi2_nu: E[S 1{S<c}] = nu P_{nu+2}(c), E[1/S 1{S<c}] = P_{nu-2}(c) / (nu - 2). Chi-square cdfs in closed form:
_P1 = math.erf(1 / math.sqrt(2))                                    # P(chi2_1 < 1)
_P3 = _P1 - math.sqrt(2 / math.pi) * math.exp(-0.5)                 # P(chi2_3 < 1)
_P5 = _P3 - 0.5 ** 1.5 * math.exp(-0.5) / (0.75 * math.sqrt(math.pi))   # P(chi2_5 < 1), Gamma(5/2) = 3 sqrt(pi) / 4
PLUS_P3_ZERO = 2 - (3 * _P5 - 2 * _P3 + _P1)
_E = math.exp(-1)                                                    # p = 4, c = 2: even degrees of freedom
PLUS_P4_ZERO = 2 - (4 * (1 - 2.5 * _E) - 4 * (1 - 2 * _E) + 2 * (1 - _E))


def tests():
    rng = random.Random(1956)
    F = {"tag": "Follow-up"}
    t = [
        fn("At theta = 0, three means", "james_stein_risk", 3, 0.0, 1.0, expected=2.0, **T),
        fn("At theta = 0, ten means, sigma = 2", "james_stein_risk", 10, 0.0, 2.0, expected=8.0, **T),
        fn("Four means, ||theta|| = 1", "james_stein_risk", 4, 1.0, 1.0, expected=_risk_p4(1.0), **T),
        fn("Four means, ||theta|| = 3", "james_stein_risk", 4, 3.0, 1.0, expected=_risk_p4(9.0), **T),
        fn("Four means, ||theta|| = 3 sigma with sigma = 0.1", "james_stein_risk", 4, 0.3, 0.1, expected=0.01 * _risk_p4(9.0), **T),
        fn("Five means, ||theta|| = 2", "james_stein_risk", 5, 2.0, 1.0, **T),
        fn("Three means, tiny theta", "james_stein_risk", 3, 1e-3, 1.0, **T),
        fn("Ten means far away: risk close to p", "james_stein_risk", 10, 1000.0, 1.0, **T),
        fn("Fifty means, ||theta|| = 40, sigma = 2", "james_stein_risk", 50, 40.0, 2.0, **T),
    ]
    t += [
        fn("Two hundred means, ||theta|| = 5", "james_stein_risk", 200, 5.0, 1.0, hidden=True, **T),
        fn("Three means, ||theta|| = 250", "james_stein_risk", 3, 250.0, 1.0, hidden=True, **T),
        fn("Seven means, sigma = 1e-3, ||theta|| = 300 sigma", "james_stein_risk", 7, 0.3, 1e-3, hidden=True, **T),
        fn("Four means, ||theta|| = 20", "james_stein_risk", 4, 20.0, 1.0, expected=_risk_p4(400.0), hidden=True, **T),
    ]
    for _ in range(3):
        p = rng.randint(3, 60)
        t.append(fn(f"Random p = {p}", "james_stein_risk", p, round(rng.uniform(0, 3 * math.sqrt(p)), 3),
                    round(rng.uniform(0.2, 3), 2), hidden=True, **T))
    t += [
        fn("Follow-up: positive part at theta = 0, three means", "james_stein_plus_risk", 3, 0.0, 1.0, expected=PLUS_P3_ZERO, **F, **T),
        fn("Follow-up: positive part at theta = 0, four means, sigma = 3", "james_stein_plus_risk", 4, 0.0, 3.0,
           expected=9 * PLUS_P4_ZERO, **F, **T),
        fn("Follow-up: positive part, four means, ||theta|| = 1", "james_stein_plus_risk", 4, 1.0, 1.0, **F, **T),
        fn("Follow-up: positive part, three means, ||theta|| = 3", "james_stein_plus_risk", 3, 3.0, 1.0, **F, **T),
        fn("Follow-up: far away the two coincide", "james_stein_plus_risk", 10, 1000.0, 1.0, **F, **T),
        fn("Follow-up: two hundred means, ||theta|| = 5", "james_stein_plus_risk", 200, 5.0, 1.0, hidden=True, **F, **T),
        fn("Follow-up: two hundred means, ||theta|| = 14", "james_stein_plus_risk", 200, 14.0, 1.0, hidden=True, **F, **T),
        fn("Follow-up: a hundred means at theta = 0", "james_stein_plus_risk", 100, 0.0, 1.0, hidden=True, **F, **T),
        fn("Follow-up: thirty means, ||theta|| = 6, sigma = 0.5", "james_stein_plus_risk", 30, 3.0, 0.5, hidden=True, **F, **T),
        fn("Follow-up: six means, ||theta|| = 1.5", "james_stein_plus_risk", 6, 1.5, 1.0, hidden=True, **F, **T),
    ]
    return t
