import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-15}


def _phi(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


Z975 = 1.959963984540054          # z_{0.975}


def tests():
    rng = random.Random(4509)
    t = [
        fn("No effect: power is alpha", "power_two_sided", 0.0, 1.0, 100, 0.05, expected=0.05, **T),
        fn("Effect 1, n = 1", "power_two_sided", 1.0, 1.0, 1, 0.05, expected=_phi(1 - Z975) + _phi(-1 - Z975), **T),
        fn("Expected statistic at the critical value", "power_two_sided", Z975 / 10, 1.0, 100, 0.05,
           expected=0.5 + _phi(-2 * Z975), **T),
        fn("A negative effect", "power_two_sided", -0.3, 2.0, 50, 0.01, **T),
        fn("Very strict alpha", "power_two_sided", 0.2, 1.0, 400, 1e-10, **T),
        fn("80% power for half a standard deviation", "sample_size", 0.5, 1.0, 0.05, 0.8, expected=32),
        fn("80% power for a tenth of a standard deviation", "sample_size", 0.1, 1.0, 0.05, 0.8, expected=785),
        fn("90% power at 1%", "sample_size", 0.3, 2.0, 0.01, 0.9, expected=662),
        # target barely above alpha: the far tail matters, and (z_a + z_b)^2 says 17
        fn("Low target power: count both tails", "sample_size", 0.1, 1.0, 0.05, 0.06, expected=9),
        fn("Large effect", "sample_size", 3.0, 1.0, 0.05, 0.8, expected=1),
    ]
    for i in range(4):
        delta = round(rng.choice([-1, 1]) * 10 ** rng.uniform(-2, 0), 4)
        t.append(fn(f"Power, hidden #{i + 1}", "power_two_sided", delta, round(rng.uniform(0.5, 3), 3),
                    rng.randint(1, 5000), rng.choice([0.1, 0.05, 0.01, 0.001]), hidden=True, **T))
        t.append(fn(f"Sample size, hidden #{i + 1}", "sample_size", delta, round(rng.uniform(0.5, 3), 3),
                    rng.choice([0.1, 0.05, 0.01]), rng.choice([0.5, 0.8, 0.9, 0.95]), hidden=True))
    # n near 8e10: the far tail (1e-6) moves the answer by 192,000
    t.append(fn("A tiny effect, hidden", "sample_size", 1e-5, 1.0, 0.05, 0.8, expected=78488605094, hidden=True))
    t.append(fn("Very strict alpha and power, hidden", "sample_size", 0.2, 1.0, 1e-10, 0.999999, hidden=True))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: just significant is a coin flip", "significance_n", 0.5, 1.0, 0.05, **F, **T),
        fn("Follow-up: just significant at 1%", "significance_n", 0.1, 1.0, 0.01, **F, **T),
        # (z / delta)^2 is just under 100, so n = 100 and the expected statistic sits a hair above the critical value
        fn("Follow-up: on the critical value", "significance_n", Z975 / 10 * (1 + 1e-8), 1.0, 0.05,
           expected=[100, _phi(Z975 * 1e-8) + _phi(-Z975 * (2 + 1e-8))], **F, **T),
        fn("Follow-up: two groups, half a standard deviation", "sample_size_two_groups", 0.5, 1.0, 0.05, 0.8,
           expected=63, **F),
        fn("Follow-up: two groups, a fifth", "sample_size_two_groups", 0.2, 1.0, 0.05, 0.9, **F),
    ]
    for i in range(3):
        delta = round(10 ** rng.uniform(-2, 0), 4)
        t.append(fn(f"Follow-up: significance, hidden #{i + 1}", "significance_n", delta, 1.0,
                    rng.choice([0.05, 0.01]), hidden=True, **F, **T))
        t.append(fn(f"Follow-up: two groups, hidden #{i + 1}", "sample_size_two_groups", delta,
                    round(rng.uniform(0.5, 2), 3), 0.05, rng.choice([0.8, 0.9]), hidden=True, **F))
    return t
