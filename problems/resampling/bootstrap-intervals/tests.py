import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
EX = [1, 2, 3, 4, 10]
# ten resamples of EX (indices); their means sorted are 2.2, 2.4, 3.0, 3.6, 4.0, 4.0, 5.4, 6.0, 6.4, 7.0
EX_R = [[1, 4, 4, 1, 2], [4, 3, 4, 0, 4], [0, 3, 2, 4, 1], [1, 3, 4, 4, 3], [3, 1, 1, 1, 4],
        [3, 0, 0, 1, 4], [0, 2, 0, 2, 3], [4, 3, 3, 3, 4], [3, 1, 2, 0, 0], [1, 3, 1, 2, 3]]
# a symmetric sample with resamples in mirrored pairs: means -1.5, 1.5, -0.5, 0.5, so z0 = 0, and a = 0
SYM, SYM_R = [-3, -1, 1, 3], [[0, 0, 1, 2], [3, 3, 2, 1], [0, 1, 2, 2], [3, 2, 1, 1]]


def _stat(v, stat):
    m = sum(v) / len(v)
    return m if stat == "mean" else math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def _resamples(rng, xs, b, stat):
    """b resamples, none of whose statistics is within 1e-9 (relative) of the full sample's, so that the count of
    values below theta_hat never depends on rounding."""
    n, t, out = len(xs), _stat(xs, stat), []
    while len(out) < b:
        r = [rng.randrange(n) for _ in range(n)]
        if abs(_stat([xs[i] for i in r], stat) - t) > 1e-9 * max(1.0, abs(t)):
            out.append(r)
    return out


def tests():
    rng = random.Random(4606)
    t = [
        # B = 10, level 0.8: Q(0.1) at position 0.9 = 2.2 + 0.9 * 0.2; Q(0.9) at position 8.1 = 6.4 + 0.1 * 0.6
        fn("Percentile: worked example", "percentile_interval", EX, EX_R, "mean", 0.8, expected=[2.38, 6.46], **T),
        fn("Basic: worked example", "basic_interval", EX, EX_R, "mean", 0.8, expected=[1.54, 5.62], **T),
        fn("Percentile of the sd", "percentile_interval", EX, EX_R, "sd", 0.8, **T),
        fn("Basic of the sd", "basic_interval", EX, EX_R, "sd", 0.8, **T),
        fn("One resample", "percentile_interval", EX, [[0, 0, 1, 1, 4]], "mean", 0.9, expected=[3.2, 3.2], **T),
        # B = 2: Q(q) = 2.2 + q (3.6 - 2.2)
        # means 3.6 and 1.6: Q(0.25) = 2.1, Q(0.75) = 3.1, reflected about 4: [4.9, 5.9]
        fn("Two resamples", "basic_interval", EX, [[3, 3, 3, 3, 1], [0, 0, 0, 1, 2]], "mean", 0.5, expected=[4.9, 5.9], **T),
    ]
    for i, (n, b, stat, level, dist) in enumerate([(30, 1000, "mean", 0.95, "lognormal"), (30, 1000, "sd", 0.9, "lognormal"),
                                                   (12, 400, "sd", 0.95, "normal"), (40, 999, "mean", 0.99, "exponential")]):
        draw = {"lognormal": lambda: rng.lognormvariate(0, 1), "normal": lambda: rng.gauss(5, 2),
                "exponential": lambda: rng.expovariate(0.5)}[dist]
        xs = [round(draw(), 4) for _ in range(n)]
        R = _resamples(rng, xs, b, stat)
        t.append(fn(f"Percentile, {dist} {stat}, hidden #{i + 1}", "percentile_interval", xs, R, stat, level, hidden=True, **T))
        t.append(fn(f"Basic, {dist} {stat}, hidden #{i + 1}", "basic_interval", xs, R, stat, level, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: BCa, worked example", "bca_interval", EX, EX_R, "mean", 0.8, **F, **T),
        fn("Follow-up: BCa of the sd", "bca_interval", EX, EX_R, "sd", 0.8, **F, **T),
        fn("Follow-up: z0 = 0 and a = 0 give the percentile interval", "bca_interval", SYM, SYM_R, "mean", 0.5,
           expected=[-0.75, 0.75], **F, **T),
        # every resample mean is above theta_hat = 4: z0 would be -infinity
        fn("Follow-up: nothing below theta_hat", "bca_interval", EX, [[4, 4, 4, 4, 4], [3, 4, 4, 4, 4], [2, 3, 4, 4, 4]],
           "mean", 0.9, expected=None, **F, **T),
    ]
    for i, (n, b, stat, level, dist) in enumerate([(30, 1000, "mean", 0.95, "lognormal"), (25, 1000, "sd", 0.9, "lognormal"),
                                                   (15, 500, "mean", 0.9, "normal"), (40, 999, "sd", 0.95, "exponential")]):
        draw = {"lognormal": lambda: rng.lognormvariate(0, 1), "normal": lambda: rng.gauss(-1, 1),
                "exponential": lambda: rng.expovariate(2.0)}[dist]
        xs = [round(draw(), 4) for _ in range(n)]
        R = _resamples(rng, xs, b, stat)
        t.append(fn(f"Follow-up: BCa, {dist} {stat}, hidden #{i + 1}", "bca_interval", xs, R, stat, level, hidden=True, **F, **T))
    return t
