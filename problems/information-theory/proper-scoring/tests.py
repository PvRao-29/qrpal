import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
R = {"rtol": 1e-9, "atol": 0.0}          # relative only: the answer is about 1e-12
F = {"tag": "Follow-up"}


def _dist(rng, m, lo=0.0):
    w = [rng.random() + lo for _ in range(m)]
    return [round(v / sum(w), 8) for v in w]


def tests():
    rng = random.Random(3507)
    P = [0.7, 0.3]
    t = [
        fn("Fair coin, honest report", "expected_log_loss", [0.5, 0.5], [0.5, 0.5], expected=math.log(2), **T),
        fn("Biased coin, honest report", "expected_log_loss", P, P, **T),
        fn("A sure outcome", "expected_log_loss", [1.0, 0.0], [0.9, 0.1], expected=-math.log(0.9), **T),
        fn("Ruling out what can happen", "expected_log_loss", [0.5, 0.5], [1.0, 0.0], expected=None),
        fn("Ruling out what cannot happen", "expected_log_loss", [0.6, 0.4, 0.0], [0.5, 0.5, 0.0], **T),
        fn("Brier, fair coin", "expected_brier", [0.5, 0.5], [0.5, 0.5], expected=0.5, **T),
        fn("Brier, certainty that is right", "expected_brier", [1.0, 0.0], [1.0, 0.0], expected=0.0, **T),
        # outcome 0: score 0; outcome 1 (prob 0.3): (1 - 0)^2 + (0 - 1)^2 = 2
        fn("Brier, overconfident report", "expected_brier", P, [1.0, 0.0], expected=0.6, **T),
        fn("Log penalty for hedging to 50/50", "misreport_penalty", P, [0.5, 0.5], "log", **T),
        fn("Brier penalty for hedging to 50/50", "misreport_penalty", P, [0.5, 0.5], "brier", expected=0.08, **T),
        fn("Log penalty for overconfidence", "misreport_penalty", P, [0.99, 0.01], "log", **T),
        fn("Brier penalty for overconfidence", "misreport_penalty", P, [0.99, 0.01], "brier", **T),
        fn("Honest report, no penalty", "misreport_penalty", [0.2, 0.5, 0.3], [0.2, 0.5, 0.3], "log", expected=0.0,
           **T),
        fn("Log penalty for ruling out a possibility", "misreport_penalty", P, [1.0, 0.0], "log", expected=None),
        fn("Brier penalty for ruling out a possibility", "misreport_penalty", P, [1.0, 0.0], "brier",
           expected=0.18, **T),
    ]
    p5, q5 = _dist(rng, 5), _dist(rng, 5, 0.05)
    p50, q50 = _dist(rng, 50), _dist(rng, 50, 0.01)
    P3 = [0.375, 0.375, 0.25]
    near = [0.375 + 2 ** -20, 0.375 - 2 ** -20, 0.25]          # exact binary fractions: both sum to exactly 1
    t += [
        fn("Five outcomes: log loss", "expected_log_loss", p5, q5, hidden=True, **T),
        fn("Five outcomes: Brier", "expected_brier", p5, q5, hidden=True, **T),
        fn("Fifty outcomes: log penalty", "misreport_penalty", p50, q50, "log", hidden=True, **T),
        fn("Fifty outcomes: Brier penalty", "misreport_penalty", p50, q50, "brier", hidden=True, **T),
        fn("A report one part in a million off: log", "misreport_penalty", P3, near, "log", hidden=True,
           **R),
        fn("A report one part in a million off: Brier", "misreport_penalty", P3, near, "brier",
           hidden=True, **R),
        fn("A tiny probability on the outcome", "expected_log_loss", [0.5, 0.5], [1 - 1e-300, 1e-300], hidden=True,
           **T),
    ]

    u = 0.75 * math.log(1.5) + 0.25 * math.log(0.5)
    h = -0.75 * math.log(0.75) - 0.25 * math.log(0.25)
    t += [
        # always 50%: log loss ln 2; reliability D(0.75 || 0.5); no resolution; uncertainty H(0.75)
        fn("Follow-up: a constant 50% forecast", "log_loss_decomposition", [0.5] * 4, [1, 0, 1, 1],
           expected=[math.log(2), u, 0.0, h], **F, **T),
        fn("Follow-up: calibrated groups", "log_loss_decomposition", [0.25] * 4 + [0.75] * 4,
           [1, 0, 0, 0, 1, 1, 1, 0], expected=[h, 0.0, math.log(2) - h, math.log(2)], **F, **T),
        fn("Follow-up: a certain forecast that is right", "log_loss_decomposition", [0.0, 0.0, 0.9], [0, 0, 1], **F,
           **T),
        fn("Follow-up: a certain forecast that is wrong", "log_loss_decomposition", [1.0, 0.6, 0.6], [0, 1, 0],
           expected=None, **F),
        fn("Follow-up: three forecast levels", "log_loss_decomposition", [0.2, 0.2, 0.2, 0.5, 0.5, 0.9, 0.9, 0.9],
           [0, 1, 0, 1, 0, 1, 1, 0], **F, **T),
    ]
    for i, n in enumerate([200, 1000]):
        levels = [k / 10 for k in range(1, 10)]
        fc = [rng.choice(levels) for _ in range(n)]
        out = [int(rng.random() < min(0.95, max(0.05, f + rng.gauss(0, 0.1)))) for f in fc]
        t.append(fn(f"Follow-up: {n} decile forecasts", "log_loss_decomposition", fc, out, hidden=True, **F, **T))
    fc = [round(rng.uniform(0.05, 0.95), 2) for _ in range(300)]
    t.append(fn("Follow-up: 300 forecasts, many levels", "log_loss_decomposition", fc,
                [int(rng.random() < f) for f in fc], hidden=True, **F, **T))
    return t
