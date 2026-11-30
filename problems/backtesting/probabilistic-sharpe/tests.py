import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def _normal(rng, n, mu, sd):
    return [round(rng.gauss(mu, sd), 4) + 0.0 for _ in range(n)]


def _crashy(rng, n, mu, sd, p_crash, size):
    """Mostly small gains with an occasional large loss: negative skew and fat tails."""
    out = []
    for _ in range(n):
        r = rng.gauss(mu, sd)
        if rng.random() < p_crash:
            r -= size * (1 + rng.random())
        out.append(round(r, 4) + 0.0)
    return out


def tests():
    rng = random.Random(707)
    t = [
        fn("No edge, normal returns: 1 / sqrt(T - 1)", "sharpe_std_error", 0.0, 0.0, 3.0, 101, expected=0.1, **T),
        fn("Normal returns: (1 + SR^2 / 2) / (T - 1)", "sharpe_std_error", 0.1, 0.0, 3.0, 253,
           expected=math.sqrt(1.005 / 252), **T),
        fn("Negative skew and fat tails widen the error", "sharpe_std_error", 0.1, -2.0, 9.0, 253,
           expected=math.sqrt(1.22 / 252), **T),
        fn("Positive skew narrows it", "sharpe_std_error", 0.1, 2.0, 9.0, 253, expected=math.sqrt(0.82 / 252), **T),
        # 1 + 0.5 * 0.5 + (5 / 4) * 0.25 = 1.5625 over 24
        fn("Monthly record, two years plus one", "sharpe_std_error", 0.5, -0.5, 6.0, 25, expected=1.25 / math.sqrt(24),
           **T),
        fn("At the benchmark the PSR is one half", "psr", 0.1, 0.1, 0.0, 3.0, 253, expected=0.5, **T),
        # Phi(0.1 / sqrt(1.005 / 252)) and Phi(0.1 / sqrt(1.22 / 252)), by numerical integration of the normal density
        fn("Normal returns against zero", "psr", 0.1, 0.0, 0.0, 3.0, 253, expected=0.943345882804, **T),
        fn("The same Sharpe with negative skew and fat tails", "psr", 0.1, 0.0, -2.0, 9.0, 253,
           expected=0.924670892415, **T),
        fn("Below the benchmark", "psr", 0.05, 0.1, 0.0, 3.0, 500, **T),
        # one standard error above the benchmark: Phi(1)
        fn("One standard error above the benchmark", "psr", 0.2, 0.1, 0.0, 3.0, 103,
           expected=0.8413447460685429, **T),
        # mean 0.01, m2 = 2e-4, m3 = 0, m4 = 6.8e-8: SR = 0.632456, g3 = 0, g4 = 1.7, se = sqrt(1.07 / 4)
        fn("Five returns from the data", "psr_from_returns", [0.02, -0.01, 0.03, 0.0, 0.01], 0.0,
           expected=0.889304117122, **T),
        fn("Five returns against a higher benchmark", "psr_from_returns", [0.02, -0.01, 0.03, 0.0, 0.01], 0.5, **T),
        # mean 0, so SR = 0 and the PSR against 0 is exactly one half whatever the moments
        fn("Zero mean", "psr_from_returns", [0.03, -0.01, -0.01, -0.01], 0.0, expected=0.5, **T),
        fn("Small gains and one crash", "psr_from_returns",
           [0.01, 0.012, 0.008, 0.011, 0.009, 0.01, 0.013, -0.04, 0.01, 0.011, 0.009, 0.012], 0.0, **T),
        # each return replaced by 0.0125 - r: the same mean (0.00625) and standard deviation, the opposite skew
        fn("The same mean and standard deviation with one windfall instead", "psr_from_returns",
           [0.0025, 0.0005, 0.0045, 0.0015, 0.0035, 0.0025, -0.0005, 0.0525, 0.0025, 0.0015, 0.0035, 0.0005], 0.0, **T),
        fn("Constant returns", "psr_from_returns", [0.01, 0.01, 0.01], 0.0, expected=None),
        fn("One return", "psr_from_returns", [0.02], 0.0, expected=None),
    ]
    for i in range(2):
        t.append(fn(f"Random standard error #{i + 1}", "sharpe_std_error", round(rng.uniform(-0.3, 0.6), 3),
                    round(rng.uniform(-1.5, 1.0), 2), round(rng.uniform(4.0, 12.0), 2), rng.randint(24, 2000),
                    hidden=True, **T))
    for i in range(3):
        sr = round(rng.uniform(0.02, 0.4), 3)
        t.append(fn(f"Random PSR #{i + 1}", "psr", sr, round(sr + rng.uniform(-0.15, 0.1), 3),
                    round(rng.uniform(-1.5, 1.0), 2), round(rng.uniform(4.0, 12.0), 2), rng.randint(24, 2000),
                    hidden=True, **T))
    t.append(fn("Random normal returns, three years of days", "psr_from_returns", _normal(rng, 756, 0.0008, 0.01), 0.0,
                hidden=True, **T))
    t.append(fn("Random normal returns, five years of months", "psr_from_returns", _normal(rng, 60, 0.012, 0.04), 0.1,
                hidden=True, **T))
    t.append(fn("Crash-prone returns, two years of days", "psr_from_returns",
                _crashy(rng, 504, 0.0015, 0.006, 0.02, 0.03), 0.0, hidden=True, **T))
    t.append(fn("Crash-prone returns against a benchmark", "psr_from_returns",
                _crashy(rng, 1500, 0.0012, 0.008, 0.01, 0.04), 0.03, hidden=True, **T))

    t += [
        # 1 + 1.005 * 16.45^2 and 1 + 1.22 * 16.45^2
        fn("Follow-up: normal returns, 95%", "min_track_record", 0.1, 0.0, 0.0, 3.0, 1.645, expected=272.9555125, **F),
        fn("Follow-up: negative skew and fat tails need longer", "min_track_record", 0.1, 0.0, -2.0, 9.0, 1.645,
           expected=331.13505, **F),
        # 1 + (1 + 0.2 * 0.2 + (4 / 4) * 0.04) * (2 / 0.1)^2 = 1 + 1.08 * 400
        fn("Follow-up: against a benchmark", "min_track_record", 0.2, 0.1, -0.2, 5.0, 2.0, expected=433.0, **F),
        fn("Follow-up: at the benchmark no record is long enough", "min_track_record", 0.1, 0.1, 0.0, 3.0, 1.645,
           expected=None, tag="Follow-up"),
        fn("Follow-up: below the benchmark", "min_track_record", 0.05, 0.1, 0.0, 3.0, 1.645, expected=None,
           tag="Follow-up"),
        fn("Follow-up: an annual Sharpe of 1 on daily data (answer in days)", "min_track_record", 0.063, 0.0, 0.0, 3.0,
           1.645, **F),
        fn("Follow-up: an annual Sharpe of 1 on monthly data with a crash-prone shape (answer in months)",
           "min_track_record", 0.2887, 0.0, -1.5, 8.0, 1.645, **F),
    ]
    for i in range(4):
        sr = round(rng.uniform(0.03, 0.5), 3)
        t.append(fn(f"Follow-up: random track record #{i + 1}", "min_track_record", sr,
                    round(sr - rng.uniform(0.01, 0.2), 3), round(rng.uniform(-1.5, 1.0), 2),
                    round(rng.uniform(4.0, 12.0), 2), round(rng.uniform(1.0, 3.0), 3), hidden=True, **F))
    t.append(fn("Follow-up: hidden, below the benchmark", "min_track_record", 0.08, 0.2, -0.5, 4.0, 2.326,
                expected=None, hidden=True, tag="Follow-up"))
    return t
