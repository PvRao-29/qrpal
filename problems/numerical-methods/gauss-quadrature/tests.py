import math
import random
from engine.spec import fn

R = {"rtol": 1e-11, "atol": 1e-300}       # every node and weight to 11 digits, tiny weights included
E = {"rtol": 1e-10, "atol": 1e-14}
F = {"tag": "Follow-up"}
S3 = math.sqrt(3)


def tests():
    rng = random.Random(511)
    t = [
        fn("Legendre, one point", "gauss_legendre", 1, expected=[[0.0], [2.0]], **R),
        fn("Legendre, two points", "gauss_legendre", 2, expected=[[-1 / S3, 1 / S3], [1.0, 1.0]], **R),
        fn("Legendre, three points", "gauss_legendre", 3,
           expected=[[-math.sqrt(0.6), 0.0, math.sqrt(0.6)], [5 / 9, 8 / 9, 5 / 9]], **R),
        fn("Legendre, ten points", "gauss_legendre", 10, **R),
        fn("Hermite, one point", "gauss_hermite", 1, expected=[[0.0], [1.0]], **R),
        fn("Hermite, two points", "gauss_hermite", 2, expected=[[-1.0, 1.0], [0.5, 0.5]], **R),
        fn("Hermite, three points", "gauss_hermite", 3, expected=[[-S3, 0.0, S3], [1 / 6, 2 / 3, 1 / 6]], **R),
        fn("Hermite, eight points", "gauss_hermite", 8, **R),
    ]
    t += [
        fn("Hidden: Legendre, 20 points", "gauss_legendre", 20, hidden=True, **R),
        fn("Hidden: Legendre, 30 points", "gauss_legendre", 30, hidden=True, **R),
        fn("Hidden: Legendre, odd", "gauss_legendre", rng.choice([5, 7, 9, 13]), hidden=True, **R),
        fn("Hidden: Hermite, 20 points", "gauss_hermite", 20, hidden=True, **R),
        fn("Hidden: Hermite, 30 points", "gauss_hermite", 30, hidden=True, **R),
        fn("Hidden: Hermite, odd", "gauss_hermite", rng.choice([5, 7, 11, 15]), hidden=True, **R),
    ]

    t += [
        # e^{aX} with X ~ N(mu, sigma^2): mean exp(a mu + a^2 sigma^2 / 2); 20 points are exact to rounding here
        fn("Follow-up: lognormal mean", "normal_expectation", "exp", 1.0, 0.0, 1.0, 20, expected=math.exp(0.5), **E, **F),
        fn("Follow-up: two points on e^X", "normal_expectation", "exp", 1.0, 0.0, 1.0, 2, expected=math.cosh(1.0), **E, **F),
        fn("Follow-up: a call payoff, 10 points", "normal_expectation", "call", 1.0, 0.0, 0.2, 10, **E, **F),
        fn("Follow-up: logistic of a normal", "normal_expectation", "logistic", 1.7, 0.3, 1.0, 12, **E, **F),
        fn("Follow-up: hidden call, many points", "normal_expectation", "call", 1.1, -0.02, 0.25, 30, hidden=True, **E, **F),
        fn("Follow-up: hidden wide lognormal", "normal_expectation", "exp", 2.0, 0.1, 1.5, 25, hidden=True, **E, **F),
        fn("Follow-up: hidden logistic", "normal_expectation", "logistic", -3.0, 0.5, 2.0, 15, hidden=True, **E, **F),
        fn("Follow-up: hidden random call", "normal_expectation", "call", round(rng.uniform(0.8, 1.2), 3),
           round(rng.uniform(-0.1, 0.1), 3), round(rng.uniform(0.1, 0.5), 3), rng.randint(4, 30), hidden=True, **E, **F),
    ]
    return t
