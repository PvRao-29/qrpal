import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-9}


def tests():
    rng = random.Random(4242)

    def p_off_fair():
        d = round(rng.uniform(0.01, 0.3), 3)
        return 0.5 + d if rng.random() < 0.5 else 0.5 - d

    t = [
        fn("One step either way", "exit_time_variance", 1, 1, expected=0.0, **T),
        fn("Barriers at +1 and -2", "exit_time_variance", 1, 2, expected=2.0, **T),
        fn("Symmetric, 3 each way", "exit_time_variance", 3, 3, expected=48.0, **T),
        fn("Barriers at +2 and -5", "exit_time_variance", 2, 5, expected=90.0, **T),
        fn("Symmetric, 10 each way", "exit_time_variance", 10, 10, expected=6600.0, hidden=True, **T),
        fn("Random barriers", "exit_time_variance", rng.randint(1, 1000), rng.randint(1, 1000), hidden=True, **T),
        fn("Follow-up: one step either way", "biased_exit_time_variance", 1, 1, 0.7, expected=0.0, **F),
        fn("Follow-up: +2 and -1, p = 0.6", "biased_exit_time_variance", 2, 1, 0.6, expected=690 / 361, **F),
        fn("Follow-up: +3 and -2, p = 0.4", "biased_exit_time_variance", 3, 2, 0.4, expected=788040 / 44521, **F),
        fn("Follow-up: 5 each way, p = 0.6", "biased_exit_time_variance", 5, 5, 0.6, expected=24600 / 121, **F),
        fn("Follow-up: +10 and -4, p = 0.6", "biased_exit_time_variance", 10, 4, 0.6,
           expected=532158291942000 / 908813302489, hidden=True, **F),
        fn("Follow-up: random small barriers #1", "biased_exit_time_variance", rng.randint(1, 50), rng.randint(1, 50), p_off_fair(),
           hidden=True, **F),
        fn("Follow-up: random small barriers #2", "biased_exit_time_variance", rng.randint(1, 50), rng.randint(1, 50), p_off_fair(),
           hidden=True, **F),
        fn("Follow-up: nearly fair, a hundred steps away", "biased_exit_time_variance", 100, 80, 0.51, hidden=True, **F),
    ]
    # barriers of 10^7 last: one equation per position runs out of time here
    t += [
        fn("Ten million each way", "exit_time_variance", 10 ** 7, 10 ** 7, expected=float(10 ** 14 * (2 * 10 ** 14 - 2) // 3),
           hidden=True, **T),
        fn("Far upper barrier", "exit_time_variance", 10 ** 7, 1, hidden=True, **T),
        # pinned from a 60-digit evaluation of the closed form, which matches the exact first-step systems for small barriers
        fn("Follow-up: near lower barrier, far upper one", "biased_exit_time_variance", 10 ** 7, 3, 0.6,
           expected=521262271055915.3, hidden=True, **F),
        fn("Follow-up: drift towards the near barrier", "biased_exit_time_variance", 3, 10 ** 7, 0.6,
           expected=360.0000000000002, hidden=True, **F),
        fn("Follow-up: ten million each way, p = 0.49", "biased_exit_time_variance", 10 ** 7, 10 ** 7, 0.49,
           expected=1249499999999.9966, hidden=True, **F),
        fn("Follow-up: random far barriers", "biased_exit_time_variance", rng.randint(10 ** 6, 10 ** 7), rng.randint(10 ** 6, 10 ** 7),
           p_off_fair(), hidden=True, **F),
    ]
    return t
