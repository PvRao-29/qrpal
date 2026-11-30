import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(303)
    t = [
        fn("Symmetric moves, zero rate", "risk_neutral_prob", 1.2, 0.8, 0, 1, expected=0.5, **T),
        fn("Arbitrage: the bond beats the stock", "risk_neutral_prob", 1.1, 1.05, 0.2, 1, expected=None, **T),
        fn("Arbitrage: the stock beats the bond", "risk_neutral_prob", 1.05, 0.95, -0.1, 1, expected=None, **T),
        fn("A positive rate", "risk_neutral_prob", 1.1, 0.9, 0.12, 0.25, **T),
        fn("Call by hand", "one_step_price", 100, 100, 1.2, 0.8, 0, 1, "call", expected=[10.0, 0.5, -40.0], **T),
        fn("Put by hand", "one_step_price", 100, 100, 1.2, 0.8, 0, 1, "put", expected=[10.0, -0.5, 60.0], **T),
        # the classic 20 -> 22 or 18 example: 0.633 for the 21 call, 0.25 shares
        fn("Textbook call: 20 to 22 or 18", "one_step_price", 20, 21, 1.1, 0.9, 0.12, 0.25, "call",
           expected=[0.633, 0.25, -4.367], rtol=1e-3, atol=1e-3),
        fn("Deep out of the money call is worthless", "one_step_price", 100, 150, 1.2, 0.8, 0.05, 1, "call",
           expected=[0.0, 0.0, 0.0], **T),
        fn("Arbitrage: no price", "one_step_price", 100, 100, 1.02, 1.01, 0.05, 1, "put", expected=None, **T),
    ]
    for i in range(4):
        u = round(rng.uniform(1.01, 1.6), 4)
        d = round(rng.uniform(0.5, 0.99), 4)
        r, dt = round(rng.uniform(-0.02, 0.1), 4), round(rng.uniform(0.05, 2), 3)
        S, K = round(rng.uniform(20, 200), 2), round(rng.uniform(20, 200), 2)
        t.append(fn(f"Random one step #{i + 1}", "one_step_price", S, K, u, d, r, dt, rng.choice(["call", "put"]),
                    hidden=True, **T))
        t.append(fn(f"Random q #{i + 1}", "risk_neutral_prob", u, d, r, dt, hidden=True, **T))

    t += [
        # payoffs 0, 4, 36 with probabilities 1/4, 1/2, 1/4
        fn("Follow-up: two-step European put by hand", "two_step_price", 100, 100, 1.2, 0.8, 0, 1, "put", False,
           expected=11.0, **F, **T),
        fn("Follow-up: zero rate, American put = European", "two_step_price", 100, 100, 1.2, 0.8, 0, 1, "put", True,
           expected=11.0, **F, **T),
        fn("Follow-up: American put with a high rate", "two_step_price", 50, 52, 1.2, 0.8, 0.05, 1, "put", True, **F, **T),
        fn("Follow-up: European put with a high rate", "two_step_price", 50, 52, 1.2, 0.8, 0.05, 1, "put", False, **F, **T),
        fn("Follow-up: American call, no dividends", "two_step_price", 50, 52, 1.2, 0.8, 0.05, 1, "call", True, **F, **T),
        fn("Follow-up: arbitrage", "two_step_price", 50, 52, 1.2, 1.1, 0.2, 1, "call", False, expected=None, **F, **T),
    ]
    for i in range(4):
        u = round(rng.uniform(1.05, 1.5), 4)
        d = round(1 / u + rng.uniform(-0.05, 0.05), 4)
        r, dt = round(rng.uniform(0.0, 0.15), 4), round(rng.uniform(0.25, 1), 3)
        S, K = round(rng.uniform(50, 150), 2), round(rng.uniform(50, 150), 2)
        t.append(fn(f"Follow-up: random two-step #{i + 1}", "two_step_price", S, K, u, d, r, dt,
                    rng.choice(["call", "put"]), rng.choice([True, False]), hidden=True, **F, **T))
    return t
