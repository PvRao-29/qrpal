import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 0.0}
EX = [1.5, -0.5, 2.0, 0.25]


def _diffs(rng, n, mu, sd, cap=50.0):
    return [max(-cap, min(cap, round(rng.gauss(mu, sd), 2))) for _ in range(n)]


def tests():
    rng = random.Random(4607)
    t = [
        # flipped subsets of {150, 50, 200, 25} cents with sum <= 50: {}, {50}, {25}
        fn("Worked example", "sign_flip_p_value", EX, expected=3 / 16, **T),
        fn("Every day positive, 30 days", "sign_flip_p_value", [round(0.5 + 0.01 * i, 2) for i in range(30)],
           expected=2 ** -30, **T),
        fn("A single negative day", "sign_flip_p_value", [-2.5], expected=1.0, **T),
        fn("A single positive day", "sign_flip_p_value", [2.5], expected=0.5, **T),
        # four +-1 values: the sum is >= 0 when at least two are +1, 11 of 16 patterns
        fn("Equal magnitudes, sum zero", "sign_flip_p_value", [1, 1, -1, -1], expected=11 / 16, **T),
        fn("Zeros change nothing", "sign_flip_p_value", [1.5, -0.5, 0, 2.0, 0, 0.25, 0], expected=3 / 16, **T),
        fn("Mostly negative", "sign_flip_p_value", [-1.2, -0.7, 0.3, -2.25, -0.05, 1.1], **T),
    ]
    for i, (n, mu, sd) in enumerate([(30, 0.6, 2.0), (30, 0.0, 10.0), (24, 1.5, 3.0)]):
        t.append(fn(f"Random paired days, hidden #{i + 1}", "sign_flip_p_value", _diffs(rng, n, mu, sd), hidden=True, **T))
    t.append(fn("Large magnitudes, hidden", "sign_flip_p_value", _diffs(rng, 30, 8.0, 30.0), hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: two-sided, worked example", "sign_flip_p_value_two_sided", EX, expected=6 / 16, **F, **T),
        fn("Follow-up: two-sided, sum exactly zero", "sign_flip_p_value_two_sided", [1, 1, -1, -1], expected=1.0, **F, **T),
        fn("Follow-up: two-sided, all positive", "sign_flip_p_value_two_sided", [0.1] * 20, expected=2 ** -19, **F, **T),
        fn("Follow-up: two-sided, mixed", "sign_flip_p_value_two_sided", [-1.2, -0.7, 0.3, -2.25, -0.05, 1.1], **F, **T),
        # ranks of 0.25, 0.5, 1.5, 2.0 are 1..4; W+ = 3 + 4 + 1 = 8; subsets of {1,2,3,4} with sum >= 8: three
        fn("Follow-up: signed rank, worked example", "signed_rank_p_value", EX, expected=3 / 16, **F, **T),
        fn("Follow-up: signed rank drops zeros", "signed_rank_p_value", [0, 0, 1.0], expected=0.5, **F, **T),
        fn("Follow-up: signed rank, nothing but zeros", "signed_rank_p_value", [0, 0], expected=1.0, **F, **T),
        fn("Follow-up: signed rank with tied magnitudes", "signed_rank_p_value", [1, -1, 2, 2, -3], **F, **T),
    ]
    t.append(fn("Follow-up: two-sided, hidden", "sign_flip_p_value_two_sided", _diffs(rng, 30, 0.4, 1.5), hidden=True, **F, **T))
    t.append(fn("Follow-up: two-sided, many zeros, hidden", "sign_flip_p_value_two_sided",
                [0.0] * 8 + _diffs(rng, 20, -0.8, 1.0), hidden=True, **F, **T))
    t.append(fn("Follow-up: signed rank, hidden", "signed_rank_p_value", _diffs(rng, 30, 0.3, 1.0), hidden=True, **F, **T))
    t.append(fn("Follow-up: signed rank, coarse ticks with ties, hidden", "signed_rank_p_value",
                [rng.choice([-3, -2, -1, 0, 1, 2, 3, 4]) * 0.5 for _ in range(28)], hidden=True, **F, **T))
    return t
