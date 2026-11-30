import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up"}


def _decay_exact(lam, y0, t):
    c = lam * lam / (lam * lam + 1)
    return (lam * lam * math.cos(t) + lam * math.sin(t)) / (lam * lam + 1) + (y0 - c) * math.exp(-lam * t)


def tests():
    rng = random.Random(512)
    h, n = 0.1, 30
    g, th = (1 + h * h) ** (n / 2), math.atan(h)
    t = [
        fn("Euler: one step of the oscillator", "euler", "oscillator", [1.0], [1.0, 0.0], 0.1, 1, expected=[1.0, -0.1], **T),
        # each Euler step rotates by atan(h) and stretches by sqrt(1 + h^2): the orbit spirals outwards
        fn("Euler: the oscillator spirals out", "euler", "oscillator", [1.0], [1.0, 0.0], 3.0, 30,
           expected=[g * math.cos(n * th), -g * math.sin(n * th)], **T),
        fn("RK4: one step of the oscillator", "rk4", "oscillator", [1.0], [1.0, 0.0], 0.1, 1,
           expected=[1 - 0.1 ** 2 / 2 + 0.1 ** 4 / 24, -0.1 + 0.1 ** 3 / 6], **T),
        fn("RK4: logistic growth", "rk4", "logistic", [1.0, 1.0], [0.5], 1.0, 1000,
           expected=[1 / (1 + math.exp(-1.0))], **T),
        fn("Euler: logistic growth", "euler", "logistic", [1.0, 1.0], [0.5], 1.0, 10, **T),
        fn("Euler: stiff decay blows up", "euler", "decay", [50.0], [2.0], 1.0, 20, **T),
        fn("RK4: the same stiff decay", "rk4", "decay", [50.0], [2.0], 1.0, 20, **T),
        fn("RK4: stiff decay, small steps", "rk4", "decay", [50.0], [2.0], 1.0, 1000, expected=[_decay_exact(50.0, 2.0, 1.0)], **T),
    ]
    t += [
        fn("Hidden: Euler on predator and prey", "euler", "lotka", [1.0, 0.5, 0.75, 0.25], [2.0, 1.0], 10.0, 500, hidden=True, **T),
        fn("Hidden: RK4 on predator and prey", "rk4", "lotka", [1.0, 0.5, 0.75, 0.25], [2.0, 1.0], 10.0, 200, hidden=True, **T),
        fn("Hidden: RK4 oscillator, long run", "rk4", "oscillator", [2.5], [0.3, -1.0], 40.0, 4000, hidden=True, **T),
        fn("Hidden: Euler oscillator, coarse", "euler", "oscillator", [3.0], [1.0, 1.0], 2.0, 7, hidden=True, **T),
        fn("Hidden: Euler decay, just stable", "euler", "decay", [10.0], [0.0], 2.0, 11, hidden=True, **T),
        fn("Hidden: RK4 beyond its stability limit", "rk4", "decay", [300.0], [1.0], 1.0, 100, hidden=True, **T),
        fn("Hidden: RK4 logistic, coarse", "rk4", "logistic", [2.0, 50.0], [1.0], 5.0, 10, hidden=True, **T),
        fn("Hidden: random logistic, Euler", "euler", "logistic", [round(rng.uniform(0.2, 3), 3), round(rng.uniform(1, 100), 2)],
           [round(rng.uniform(0.1, 1), 3)], round(rng.uniform(1, 8), 2), rng.randint(5, 400), hidden=True, **T),
        fn("Hidden: random decay, RK4", "rk4", "decay", [round(rng.uniform(0.5, 20), 3)], [round(rng.uniform(-2, 2), 3)],
           round(rng.uniform(0.5, 6), 2), rng.randint(10, 300), hidden=True, **T),
    ]

    t += [
        fn("Follow-up: no decay rate", "backward_euler_decay", 0.0, 1.5, 2.0, 10, expected=1.5, **T, **F),
        fn("Follow-up: stiff decay, large steps", "backward_euler_decay", 50.0, 2.0, 1.0, 20, **T, **F),
        fn("Follow-up: very stiff, one step", "backward_euler_decay", 1e6, 5.0, 1.0, 1, **T, **F),
        fn("Follow-up: hidden stiff, many steps", "backward_euler_decay", 1000.0, -3.0, 4.0, 400, hidden=True, **T, **F),
        fn("Follow-up: hidden mild", "backward_euler_decay", 0.5, 1.0, 10.0, 50, hidden=True, **T, **F),
        fn("Follow-up: hidden random", "backward_euler_decay", round(rng.uniform(5, 500), 2), round(rng.uniform(-3, 3), 3),
           round(rng.uniform(0.5, 5), 2), rng.randint(3, 100), hidden=True, **T, **F),
    ]
    return t
