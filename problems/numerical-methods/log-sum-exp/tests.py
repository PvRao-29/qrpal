import math
import random
from engine.spec import fn

L = {"rtol": 1e-12, "atol": 1e-14}
S = {"rtol": 1e-11, "atol": 0.0}
F = {"tag": "Follow-up"}
LN2 = math.log(2.0)


def tests():
    rng = random.Random(502)
    t = [
        fn("Two zeros", "logsumexp", [0.0, 0.0], expected=LN2, **L),
        fn("Overflow without the shift", "logsumexp", [1000.0, 1000.0], expected=1000.0 + LN2, **L),
        fn("Underflow without the shift", "logsumexp", [-1000.0, -1000.0], expected=-1000.0 + LN2, **L),
        fn("Empty", "logsumexp", [], expected=None),
        fn("One term", "logsumexp", [-3.25], expected=-3.25, **L),
        fn("A ladder", "logsumexp", [1.0, 2.0, 3.0], **L),
        fn("Softmax of 0 and ln 3", "softmax", [0.0, math.log(3.0)], expected=[0.25, 0.75], **S),
        fn("Softmax of equal huge scores", "softmax", [1000.0, 1000.0, 1000.0, 1000.0], expected=[0.25] * 4, **S),
        fn("Softmax with a tiny probability", "softmax", [-800.0, -1500.0], **S),
        fn("Softmax of nothing", "softmax", [], expected=[]),
    ]
    for i in range(3):
        c = rng.choice([-900.0, -300.0, 0.0, 400.0])
        xs = [round(c + rng.gauss(0, 30), 4) for _ in range(rng.randint(5, 400))]
        t.append(fn(f"Hidden log-likelihoods #{i + 1}", "logsumexp", xs, hidden=True, **L))
    t.append(fn("Hidden: one dominant term", "logsumexp", [-1000.0, 1000.0, -999.0], hidden=True, **L))
    t.append(fn("Hidden: many equal terms", "logsumexp", [-745.5] * 1000, hidden=True, **L))
    for i in range(2):
        xs = [round(rng.uniform(-20, 20), 4) for _ in range(rng.randint(3, 30))]
        t.append(fn(f"Hidden softmax, moderate #{i + 1}", "softmax", xs, hidden=True, **S))
    t.append(fn("Hidden softmax, scores near 1000", "softmax", [999.0, 1000.0, 300.5, 1000.0], hidden=True, **S))
    t.append(fn("Hidden softmax, all below -900", "softmax", [-950.0, -901.5, -1000.0, -1650.0], hidden=True, **S))

    t += [
        fn("Follow-up: ln(1 - 1/2)", "log_sub_exp", 0.0, -LN2, expected=-LN2, **L, **F),
        fn("Follow-up: large arguments", "log_sub_exp", 1000.0, 999.0, expected=1000.0 + math.log(1 - math.exp(-1)), **L, **F),
        # ln(1 - e^-40) = -e^-40 - e^-80/2 - ...: 1 - e^-40 rounds to 1, so log(1 - e^d) returns 0
        fn("Follow-up: a wide gap", "log_sub_exp", 0.0, -40.0, expected=-math.exp(-40) - math.exp(-80) / 2, **L, **F),
        fn("Follow-up: equal arguments", "log_sub_exp", 1.0, 1.0, expected=None, **F),
        fn("Follow-up: b above a", "log_sub_exp", 1.0, 2.0, expected=None, **F),
        fn("Follow-up: hidden tiny gap", "log_sub_exp", 5.0, 5.0 - 1e-12, hidden=True, **L, **F),
        fn("Follow-up: hidden tiny gap, large values", "log_sub_exp", -700.0, -700.0 - 3.7e-9, hidden=True, **L, **F),
        fn("Follow-up: hidden gap of 1000", "log_sub_exp", 10.0, -990.0, hidden=True, **L, **F),
        fn("Follow-up: hidden gap of 37", "log_sub_exp", 0.0, -37.0, hidden=True, **L, **F),
        fn("Follow-up: hidden gap near ln 2", "log_sub_exp", 2.5, 2.5 - 0.69, hidden=True, **L, **F),
        fn("Follow-up: hidden random", "log_sub_exp", round(rng.uniform(-50, 50), 4), round(rng.uniform(-60, -51), 4), hidden=True, **L, **F),
    ]
    return t
