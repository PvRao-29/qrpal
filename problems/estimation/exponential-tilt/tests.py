import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
POIS = list(range(61)), [1 / math.factorial(k) for k in range(61)]          # Poisson base, truncated at 60
BIN = list(range(11)), [float(math.comb(10, k)) for k in range(11)]         # Binomial(10, .) base


def _family(rng):
    k = rng.randint(2, 12)
    values = sorted(round(v, 3) for v in rng.sample([x / 4 for x in range(-40, 41)], k))
    weights = [round(10 ** rng.uniform(-3, 3), 6) for _ in values]
    return values, weights


def tests():
    rng = random.Random(4504)
    t = [
        fn("A fair coin", "tilted_family", [0, 1], [1, 1], 0.0, expected=[math.log(2), 0.5, 0.25], **T),
        fn("A coin tilted to 3/4", "tilted_family", [0, 1], [1, 1], math.log(3), expected=[math.log(4), 0.75, 3 / 16], **T),
        fn("Three points, no tilt", "tilted_family", [-1, 0, 1], [1, 2, 1], 0.0, expected=[math.log(4), 0.0, 0.5], **T),
        fn("Poisson base gives Poisson(3)", "tilted_family", *POIS, math.log(3), expected=[3.0, 3.0, 3.0], **T),
        fn("Binomial base gives Binomial(10, 0.3)", "tilted_family", *BIN, math.log(3 / 7),
           expected=[-10 * math.log(0.7), 3.0, 2.1], **T),
        # nearly all mass on 2: the variance is about e^-30, far below the rounding error of E[X^2] - E[X]^2
        fn("Strong tilt: a tiny variance", "tilted_family", [0, 1, 2], [1, 1, 1], 30.0, **T),
        # e^(800 * 2) overflows a double; A is 1600 + log(1 + e^-800 + e^-1600)
        fn("A huge tilt", "tilted_family", [0, 1, 2], [1, 1, 1], 800.0, expected=[1600.0, 2.0, 0.0],
           rtol=1e-9, atol=1e-30),
        fn("A huge negative tilt", "tilted_family", [0, 1, 2], [1, 5, 1], -800.0, expected=[0.0, 0.0, 0.0],
           rtol=1e-9, atol=1e-30),
    ]
    for i in range(4):
        values, weights = _family(rng)
        t.append(fn(f"Random family, hidden #{i + 1}", "tilted_family", values, weights, round(rng.uniform(-8, 8), 4),
                    hidden=True, **T))
    t.append(fn("Random family, strong tilt, hidden", "tilted_family", [0.5, 1.5, 2.5, 3.0], [2.0, 1.0, 0.5, 0.01],
                45.0, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        # (3/4)^2 (1/4) / (1/2)^3 = 9/8
        fn("Follow-up: likelihood ratio, three flips", "tilted_log_lr", [0, 1], [1, 1], [1, 1, 0], math.log(3), 0.0,
           expected=math.log(9 / 8), **F, **T),
        fn("Follow-up: likelihood ratio, no data", "tilted_log_lr", [0, 1], [1, 1], [], 1.0, 0.0, expected=0.0, **F, **T),
        fn("Follow-up: likelihood ratio, Poisson base", "tilted_log_lr", *POIS, [3, 0, 2, 5, 1, 4], math.log(2.5),
           math.log(3.5), **F, **T),
        # 2000 observations and a large tilt: n A(eta) is large, the ratio is a difference of large numbers
        fn("Follow-up: likelihood ratio, many observations", "tilted_log_lr", [0, 1, 2], [1, 1, 1],
           [rng.choice([0, 1, 2, 2, 2]) for _ in range(2000)], 3.0, 2.9, **F, **T),
        fn("Follow-up: MLE of a coin", "tilted_mle", [0, 1], [1, 1], [1, 1, 0, 1], expected=math.log(3), **F, **T),
        fn("Follow-up: MLE of a Poisson rate", "tilted_mle", *POIS, [2, 3, 1, 4], expected=math.log(2.5), **F, **T),
        fn("Follow-up: MLE of a binomial p", "tilted_mle", *BIN, [3, 2, 4, 3, 3], expected=math.log(3 / 7), **F, **T),
        fn("Follow-up: all heads, no finite MLE", "tilted_mle", [0, 1], [1, 1], [1, 1, 1], expected=None, **F),
        fn("Follow-up: everything at the bottom", "tilted_mle", [0, 1, 2], [1, 3, 1], [0, 0], expected=None, **F),
        fn("Follow-up: one support point", "tilted_mle", [4], [1], [4, 4], expected=None, **F),
    ]
    for i in range(4):
        values, weights = _family(rng)
        n = rng.choice([3, 50, 2000])
        xs = [rng.choice(values) for _ in range(n)]
        if min(xs) == max(xs):
            xs.append(values[0] if xs[0] != values[0] else values[-1])
        t.append(fn(f"Follow-up: MLE, hidden #{i + 1}", "tilted_mle", values, weights, xs, hidden=True, **F, **T))
        t.append(fn(f"Follow-up: likelihood ratio, hidden #{i + 1}", "tilted_log_lr", values, weights, xs,
                    round(rng.uniform(-3, 3), 3), round(rng.uniform(-3, 3), 3), hidden=True, **F, **T))
    return t
