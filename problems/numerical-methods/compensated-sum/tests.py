import random
from engine.spec import fn

T = {"rtol": 2e-15, "atol": 0.0}
E = {"rtol": 1e-9, "atol": 0.0}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(504)
    tenths = [0.1] * 32768
    t = [
        fn("Ten tenths", "kahan_sum", [0.1] * 10, expected=1.0, **T),
        fn("A big term then many tiny ones", "kahan_sum", [1.0] + [1e-16] * 10000, expected=1.000000000001, **T),
        fn("Empty", "kahan_sum", [], expected=0.0, **T),
        fn("32768 tenths", "kahan_sum", tenths, expected=3276.8, **T),
        fn("Pairwise: three terms", "pairwise_sum", [1.0, 2.0, 3.0], expected=6.0, **T),
        fn("Pairwise: one term", "pairwise_sum", [2.5], expected=2.5, **T),
        fn("Pairwise: 32768 tenths", "pairwise_sum", tenths, expected=3276.8, **T),
    ]
    for i in range(2):
        xs = [round(rng.uniform(0, 100), 2) for _ in range(rng.randint(20000, 40000))]
        t.append(fn(f"Hidden: prices #{i + 1}", "kahan_sum", xs, hidden=True, **T))
        t.append(fn(f"Hidden: prices, pairwise #{i + 1}", "pairwise_sum", xs, hidden=True, **T))
    xs = [1 / k for k in range(1, 30001)]
    t.append(fn("Hidden: harmonic numbers", "kahan_sum", xs, hidden=True, **T))
    t.append(fn("Hidden: harmonic numbers, pairwise", "pairwise_sum", xs, hidden=True, **T))
    xs = [1e6] + [rng.uniform(0.5, 1.5) * 1e-8 for _ in range(30000)]
    t.append(fn("Hidden: dust added to a big balance", "kahan_sum", xs, hidden=True, **T))
    xs = [rng.uniform(-1, 3) for _ in range(30000)]
    t.append(fn("Hidden: mixed signs", "kahan_sum", xs, hidden=True, **T))
    t.append(fn("Hidden: mixed signs, pairwise", "pairwise_sum", xs, hidden=True, **T))
    t.append(fn("Hidden: huge magnitudes", "kahan_sum", [1e300 / 3] * 1000 + [7e290] * 1000, hidden=True, **T))

    t += [
        fn("Follow-up: Kahan's blind spot", "neumaier_sum", [1.0, 1e100, 1.0, -1e100], expected=2.0, **T, **F),
        fn("Follow-up: Neumaier on ordinary data", "neumaier_sum", [0.1] * 10, expected=1.0, **T, **F),
        fn("Follow-up: Neumaier, tenths", "neumaier_sum", tenths, expected=3276.8, **T, **F),
        fn("Follow-up: hidden cancellation", "neumaier_sum", [3.0, 1e20, -0.5, -1e20, 1e-5], hidden=True, **T, **F),
        fn("Follow-up: hidden big terms that cancel", "neumaier_sum",
           [x for k in range(500) for x in (1e16 + 2.0 * k, 0.25, -(1e16 + 2.0 * k))], hidden=True, **T, **F),
        fn("Follow-up: hidden random", "neumaier_sum", [rng.uniform(0, 10) for _ in range(20000)], hidden=True, **T, **F),
        fn("Follow-up: errors of ten tenths", "summation_errors", [0.1] * 10,
           expected=[-1.6653345369377348e-16, -5.551115123125783e-17], **E, **F),
        fn("Follow-up: errors with tiny terms", "summation_errors", [1.0] + [1e-16] * 10000, **E, **F),
        fn("Follow-up: errors of an exact sum", "summation_errors", [0.5, 0.25, 1.0], expected=[0.0, 0.0], **E, **F),
        fn("Follow-up: hidden errors, prices", "summation_errors",
           [round(rng.uniform(0, 100), 2) for _ in range(5000)], hidden=True, **E, **F),
        fn("Follow-up: hidden errors, Kahan's blind spot", "summation_errors", [1.0, 1e100, 1.0, -1e100], hidden=True, **E, **F),
    ]
    return t
