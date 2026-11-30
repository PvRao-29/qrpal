import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}


def _vec(rng, n, lo, hi, nd=2):
    return [round(rng.uniform(lo, hi), nd) for _ in range(n)]


def tests():
    rng = random.Random(110)
    t = [
        fn("Equal weights, different prices", "log_allocation", [1, 1], [1, 2], 12, expected=[6.0, 3.0], **T),
        fn("Different weights, equal prices", "log_allocation", [3, 1], [1, 1], 8, expected=[6.0, 2.0], **T),
        fn("Three goods", "log_allocation", [2, 1, 1], [1, 2, 4], 8, expected=[4.0, 1.0, 0.5], **T),
        fn("One good takes the whole budget", "log_allocation", [0.7], [2.5], 10, expected=[4.0], **T),
        fn("Doubling every weight changes nothing", "log_allocation", [6, 2], [1, 1], 8, expected=[6.0, 2.0], **T),
        fn("Fractional inputs", "log_allocation", [0.5, 1.5, 2.0], [0.25, 3.0, 8.0], 20, expected=[10.0, 2.5, 1.25], **T),
    ]
    for i, n in enumerate([2, 3, 6, 40]):
        t.append(fn(f"Random goods #{i + 1}", "log_allocation", _vec(rng, n, 0.2, 5), _vec(rng, n, 0.2, 9),
                    round(rng.uniform(1, 200), 1), hidden=True, **T))

    t += [
        fn("Follow-up: shadow price, three goods", "shadow_price", [2, 1, 1], [1, 2, 4], 8, expected=0.5, **T, **F),
        fn("Follow-up: shadow price ignores prices", "shadow_price", [2, 1, 1], [9, 9, 9], 8, expected=0.5, **T, **F),
        fn("Follow-up: shadow price, one good", "shadow_price", [3], [2], 6, expected=0.5, **T, **F),
        fn("Follow-up: two assets", "min_variance_weights", [0.1, 0.2], expected=[0.8, 0.2], **T, **F),
        fn("Follow-up: equal risk, equal weights", "min_variance_weights", [0.3, 0.3, 0.3],
           expected=[1 / 3, 1 / 3, 1 / 3], **T, **F),
        fn("Follow-up: one asset", "min_variance_weights", [0.25], expected=[1.0], **T, **F),
        fn("Follow-up: three assets", "min_variance_weights", [1, 2, 3], expected=[36 / 49, 9 / 49, 4 / 49], **T, **F),
    ]
    for i, n in enumerate([3, 12]):
        t.append(fn(f"Follow-up: random shadow price #{i + 1}", "shadow_price", _vec(rng, n, 0.2, 5), _vec(rng, n, 0.2, 9),
                    round(rng.uniform(1, 200), 1), hidden=True, **T, **F))
    for i, n in enumerate([2, 5, 30]):
        t.append(fn(f"Follow-up: random volatilities #{i + 1}", "min_variance_weights", _vec(rng, n, 0.05, 0.6, 3),
                    hidden=True, **T, **F))
    return t
