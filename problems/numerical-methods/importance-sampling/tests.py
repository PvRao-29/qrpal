import random
from engine.spec import fn

E = {"rtol": 1e-10, "atol": 0.0}
V = {"rtol": 1e-9, "atol": 0.0}
O = {"rtol": 1e-12, "atol": 1e-9}
F = {"tag": "Follow-up"}
Q3 = 0.0013498980316300946          # P(Z > 3), standard tables


def tests():
    rng = random.Random(515)
    zs = [rng.gauss(0, 1) for _ in range(2000)]
    few = [-1.2, 0.3, 0.8, 2.1, -0.4]
    t = [
        # no shift: the estimate is the fraction of draws above c
        fn("No shift is plain Monte Carlo", "is_estimate", 0.5, 0.0, few, expected=2 / 5, **E),
        fn("No draw reaches the tail", "is_estimate", 5.0, 0.0, few, expected=0.0, **E),
        fn("Shifted draws, four sigma", "is_estimate", 4.0, 4.0, zs, **E),
        fn("A small sample, shifted", "is_estimate", 3.0, 3.0, few, **E),
        fn("Plain Monte Carlo at the median", "is_relative_variance", 0.0, 0.0, expected=1.0, **V),
        fn("Plain Monte Carlo at three sigma", "is_relative_variance", 3.0, 0.0, expected=1 / Q3 - 1, **V),
        fn("Shift to the threshold", "is_relative_variance", 3.0, 3.0, **V),
        fn("Shifting too far", "is_relative_variance", 3.0, 6.0, **V),
        fn("Hidden: six sigma, shifted", "is_estimate", 6.0, 6.0, zs, hidden=True, **E),
        fn("Hidden: eight sigma, overshooting", "is_estimate", 8.0, 9.5, zs[:700], hidden=True, **E),
        fn("Hidden: a mild tail, undershooting", "is_estimate", 1.5, 0.7, zs[1000:], hidden=True, **E),
        fn("Hidden: plain Monte Carlo at eight sigma", "is_relative_variance", 8.0, 0.0, hidden=True, **V),
        fn("Hidden: eight sigma at the threshold", "is_relative_variance", 8.0, 8.0, hidden=True, **V),
        fn("Hidden: eight sigma, far overshoot", "is_relative_variance", 8.0, 12.0, hidden=True, **V),
        fn("Hidden: five sigma, small shift", "is_relative_variance", 5.0, 1.0, hidden=True, **V),
        fn("Hidden: random tail and shift", "is_relative_variance", round(rng.uniform(1, 7), 3), round(rng.uniform(0, 9), 3),
           hidden=True, **V),
    ]
    t += [
        fn("Follow-up: at the median", "optimal_theta", 0.0, **O, **F),
        fn("Follow-up: three sigma", "optimal_theta", 3.0, **O, **F),
        fn("Follow-up: hidden eight sigma", "optimal_theta", 8.0, hidden=True, **O, **F),
        fn("Follow-up: hidden one sigma", "optimal_theta", 1.0, hidden=True, **O, **F),
        fn("Follow-up: hidden random", "optimal_theta", round(rng.uniform(0.5, 7.5), 3), hidden=True, **O, **F),
    ]
    return t
