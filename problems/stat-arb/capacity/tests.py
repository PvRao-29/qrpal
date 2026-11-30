import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
FU = {"tag": "Follow-up"}


def book(rng, n):
    raw = [rng.uniform(0.2, 1) for _ in range(n)]
    fr = [round(0.3 * r / sum(raw), 6) for r in raw]                     # 30% of AUM traded per rebalance
    vols = [round(rng.uniform(0.01, 0.04), 4) for _ in range(n)]
    volumes = [round(10 ** rng.uniform(6.5, 9.5), -3) for _ in range(n)]
    return fr, vols, volumes


def tests():
    rng = random.Random(9518)
    b20, b200 = book(rng, 20), book(rng, 200)
    t = [
        fn("Impact coefficient by hand", "impact_coefficient", [0.25], [0.02], [1e6], 0.5, 100, expected=1.25e-4, **T),
        fn("Twice the volume, 1/sqrt(2) the impact", "impact_coefficient", [0.25], [0.02], [2e6], 0.5, 100, expected=1.25e-4 / 2 ** 0.5, **T),
        fn("Twenty names, daily rebalancing", "impact_coefficient", *b20, 0.7, 252, **T),
        fn("Two hundred names, weekly, hidden", "impact_coefficient", *b200, 0.9, 52, hidden=True, **T),
        fn("Capacity by hand", "capacity", 0.08, 0.02, 2e-5, expected=[4e6, 8e4, 9e6], **T),
        fn("Costs eat the whole alpha", "capacity", 0.05, 0.05, 1e-5, expected=None),
        fn("A real-sized strategy", "capacity", 0.06, 0.015, 3.2e-6, **T),
        fn("A strong but illiquid signal", "capacity", 0.4, 0.05, 5e-4, **T),
        fn("A tiny edge, hidden", "capacity", 0.0201, 0.02, 1e-7, hidden=True, **T),
        fn("Capacity, hidden", "capacity", 0.12, 0.03, 4.4e-6, hidden=True, **T),

        fn("Follow-up: twins split evenly", "allocate", 1e6, [0.1, 0.1], [1e-4, 1e-4], expected=[5e5, 5e5], **FU, **T),
        fn("Follow-up: small capital goes to the best", "allocate", 100, [0.1, 0.01], [1e-4, 1e-4], expected=[100.0, 0.0], **FU, **T),
        fn("Follow-up: no capital", "allocate", 0, [0.1, 0.05], [1e-4, 1e-5], expected=[0.0, 0.0], **FU, **T),
        fn("Follow-up: three strategies, a billion", "allocate", 1e9, [0.1, 0.05, 0.02], [1e-5, 2e-6, 1e-7], **FU, **T),
        fn("Follow-up: three strategies, a thousand", "allocate", 1e3, [0.1, 0.05, 0.02], [1e-5, 2e-6, 1e-7], **FU, **T),
    ]
    for i in range(3):
        n = rng.randint(4, 12)
        alphas = [round(rng.uniform(0.005, 0.2), 4) for _ in range(n)]
        ks = [float(f"{10 ** rng.uniform(-7, -4):.3g}") for _ in range(n)]
        t.append(fn(f"Follow-up: hidden #{i + 1}", "allocate", float(f"{10 ** rng.uniform(5, 10):.4g}"), alphas, ks, hidden=True, **FU, **T))
    return t
