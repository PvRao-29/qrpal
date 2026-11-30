import random
from engine.spec import fn

E = {"rtol": 1e-10, "atol": 1e-12}
V = {"rtol": 1e-8, "atol": 0.0}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(514)
    us = [rng.random() for _ in range(2000)]
    small = [0.1, 0.4, 0.7, 0.9]
    t = [
        # a linear f is integrated exactly by both methods, whatever the uniforms
        fn("Antithetic on a line is exact", "antithetic_estimate", "poly", [3.0, 2.0], small, expected=3.5, **E),
        fn("Control variate on a line is exact", "control_variate_estimate", "poly", [3.0, 2.0], small, expected=3.5, **E),
        fn("Antithetic, four uniforms, u^2", "antithetic_estimate", "poly", [1.0, 0.0, 0.0], small, **E),
        fn("Control variate, four uniforms, u^2", "control_variate_estimate", "poly", [1.0, 0.0, 0.0], small, **E),
        fn("Antithetic, e^U, 2000 draws", "antithetic_estimate", "exp", 1.0, us, **E),
        fn("Control variate, e^U, 2000 draws", "control_variate_estimate", "exp", 1.0, us, **E),
        fn("Hidden: antithetic, e^{-3U}", "antithetic_estimate", "exp", -3.0, us[:500], hidden=True, **E),
        fn("Hidden: control variate, quartic", "control_variate_estimate", "poly", [1.0, -2.0, 0.5, 3.0, 1.0], us[500:1300], hidden=True, **E),
        fn("Hidden: control variate, big constant", "control_variate_estimate", "poly", [1.0, 1.0, 1000.0], us[:1000], hidden=True, **E),
        fn("Hidden: antithetic, two uniforms", "antithetic_estimate", "exp", 2.5, [0.25, 0.8], hidden=True, **E),
    ]
    t += [
        # Var u^2 = 4/45, Var((u^2 + (1-u)^2)/2) = Var(u^2 - u) = 1/180: 16/180 / (2/180) = 8
        fn("Follow-up: antithetic factor for u^2", "antithetic_vrf", "poly", [1.0, 0.0, 0.0], expected=8.0, **V, **F),
        # rho(u^2, u)^2 = 15/16
        fn("Follow-up: control factor for u^2", "control_vrf", "poly", [1.0, 0.0, 0.0], expected=16.0, **V, **F),
        # (u - 1/2)^2 is symmetric about 1/2: the antithetic pair is perfectly correlated and doubles the variance
        fn("Follow-up: antithetic can hurt", "antithetic_vrf", "poly", [1.0, -1.0, 0.25], expected=0.5, **V, **F),
        fn("Follow-up: an uncorrelated control", "control_vrf", "poly", [1.0, -1.0, 0.25], expected=1.0, **V, **F),
        fn("Follow-up: a line has no variance left", "antithetic_vrf", "poly", [2.0, 1.0], expected=None, **F),
        fn("Follow-up: a constant has no variance", "control_vrf", "poly", [5.0], expected=None, **F),
        fn("Follow-up: e^U, antithetic", "antithetic_vrf", "exp", 1.0, **V, **F),
        fn("Follow-up: e^U, control", "control_vrf", "exp", 1.0, **V, **F),
        fn("Follow-up: hidden big constant, antithetic", "antithetic_vrf", "poly", [1.0, 1.0, 1000.0], hidden=True, **V, **F),
        fn("Follow-up: hidden big constant, control", "control_vrf", "poly", [0.5, 0.0, -2.0, 1e6], hidden=True, **V, **F),
        fn("Follow-up: hidden steep exponential", "antithetic_vrf", "exp", 5.0, hidden=True, **V, **F),
        fn("Follow-up: hidden decaying exponential", "control_vrf", "exp", -3.0, hidden=True, **V, **F),
        fn("Follow-up: hidden gentle exponential", "antithetic_vrf", "exp", 0.5, hidden=True, **V, **F),
        fn("Follow-up: hidden control, line", "control_vrf", "poly", [-4.0, 7.0], hidden=True, expected=None, **F),
        fn("Follow-up: hidden random cubic", "antithetic_vrf", "poly", [round(rng.uniform(-3, 3), 2) for _ in range(4)],
           hidden=True, **V, **F),
        fn("Follow-up: hidden random quartic", "control_vrf", "poly", [round(rng.uniform(-3, 3), 2) for _ in range(5)],
           hidden=True, **V, **F),
    ]
    return t
