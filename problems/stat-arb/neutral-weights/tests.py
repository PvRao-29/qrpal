import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
FU = {"tag": "Follow-up"}

W = [100, -80, -40]
B = [1.2, 0.8, 0.5]


def book(rng, n):
    w = [round(rng.choice([-1, 1]) * rng.uniform(1e4, 5e5), 2) for _ in range(n)]
    for i in rng.sample(range(n), n // 10):
        w[i] = 0.0
    b = [round(rng.uniform(0.3, 1.8), 3) for _ in range(n)]
    return w, b


def tests():
    rng = random.Random(9505)
    b1, b2, b3 = book(rng, 50), book(rng, 200), book(rng, 12)
    return [
        fn("Worked example: dollar neutral", "dollar_neutral", W, expected=[100, -200 / 3, -100 / 3], **T),
        fn("Worked example: beta neutral", "beta_neutral", W, B, expected=[100, -800 / 7, -400 / 7], **T),
        fn("Already neutral stays put", "dollar_neutral", [50, -20, -30], expected=[50, -20, -30], **T),
        fn("Zero positions are left alone", "dollar_neutral", [0, 60, 0, -20], expected=[0, 60, 0, -60], **T),
        fn("All long: nothing to scale", "dollar_neutral", [10, 20], expected=None),
        fn("No shorts: no beta hedge", "beta_neutral", [10, 20], [1, 1], expected=None),
        fn("Shorting a negative-beta stock adds beta", "beta_neutral", [100, -50], [1.0, -0.2], expected=None),
        fn("Equal betas: beta neutral is dollar neutral", "beta_neutral", [30, 10, -25], [1.1, 1.1, 1.1], expected=[30, 10, -40], **T),
        fn("A 12-name book: dollar neutral", "dollar_neutral", b3[0], **T),
        fn("A 12-name book: beta neutral", "beta_neutral", *b3, **T),
        fn("50 names: dollar neutral, hidden", "dollar_neutral", b1[0], hidden=True, **T),
        fn("50 names: beta neutral, hidden", "beta_neutral", *b1, hidden=True, **T),
        fn("200 names: beta neutral, hidden", "beta_neutral", *b2, hidden=True, **T),

        fn("Follow-up: worked example", "hedge_both", W, B, 1.0, 0.3, expected=[-60.0, 80.0], **FU, **T),
        fn("Follow-up: index future and cash", "hedge_both", W, B, 1.0, 0.0, expected=[-36.0, 56.0], **FU, **T),
        fn("Follow-up: identical hedges cannot separate the two", "hedge_both", W, B, 0.9, 0.9, expected=None, **FU),
        fn("Follow-up: an already neutral book needs nothing", "hedge_both", [100, -100], [1, 1], 1.5, 0.5, expected=[0.0, 0.0], **FU, **T),
        fn("Follow-up: 12 names", "hedge_both", *b3, 1.0, 0.4, **FU, **T),
        fn("Follow-up: 50 names, hidden", "hedge_both", *b1, 1.0, 0.25, hidden=True, **FU, **T),
        fn("Follow-up: 200 names, a negative-beta hedge, hidden", "hedge_both", *b2, 1.0, -0.3, hidden=True, **FU, **T),
    ]
