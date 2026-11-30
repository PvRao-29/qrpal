import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
LOG2PI = math.log(2 * math.pi)


def tests():
    rng = random.Random(3403)
    t = [
        fn("Bernoulli: three heads in four", "mle_bernoulli", [1, 0, 1, 1], expected=0.75, **T),
        fn("Bernoulli: all ones", "mle_bernoulli", [1, 1, 1], expected=1.0, **T),
        fn("Bernoulli: no data", "mle_bernoulli", [], expected=None),
        fn("Exponential: three waits", "mle_exponential", [0.5, 1.5, 4.0], expected=0.5, **T),
        fn("Exponential: one wait", "mle_exponential", [0.25], expected=4.0, **T),
        fn("Normal: four values", "mle_normal", [2, 4, 4, 6], expected=[4.0, 2.0], **T),
        fn("Normal: a single value", "mle_normal", [7], expected=[7.0, 0.0], **T),
        fn("Normal: no data", "mle_normal", [], expected=None),
    ]
    t.append(fn("Random coin flips", "mle_bernoulli", [1 if rng.random() < 0.37 else 0 for _ in range(60)], hidden=True, **T))
    t.append(fn("Random waits", "mle_exponential", [round(rng.expovariate(2.5) + 0.001, 3) for _ in range(25)], hidden=True, **T))
    t.append(fn("Random normal sample, n = 5", "mle_normal", [round(rng.gauss(1.5, 2.0), 3) for _ in range(5)], hidden=True, **T))
    t.append(fn("Random normal sample, n = 80", "mle_normal", [round(rng.gauss(-40.0, 0.3), 3) for _ in range(80)], hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: one point at the mean", "normal_loglik", [0], 0, 1, expected=-0.5 * LOG2PI, **F, **T),
        fn("Follow-up: four values, sigma = 2", "normal_loglik", [2, 4, 4, 6], 4, 2,
           expected=-2 * LOG2PI - 4 * math.log(2) - 1, **F, **T),
        fn("Follow-up: four values at the MLE", "normal_loglik", [2, 4, 4, 6], 4, math.sqrt(2),
           expected=-2 * (math.log(4 * math.pi) + 1), **F, **T),
        fn("Follow-up: uniform, three draws", "mle_uniform_width", [0.2, 0.9, 0.5], expected=0.9, **F, **T),
        fn("Follow-up: uniform, no data", "mle_uniform_width", [], expected=None, **F),
    ]
    xs = [round(rng.gauss(0.5, 1.2), 3) for _ in range(30)]
    t.append(fn("Follow-up: random log-likelihood", "normal_loglik", xs, round(rng.uniform(-1, 2), 3),
                round(rng.uniform(0.5, 3), 3), hidden=True, **F, **T))
    xs = [round(rng.gauss(100, 15), 2) for _ in range(12)]
    t.append(fn("Follow-up: random log-likelihood, small sigma", "normal_loglik", xs, 98.5, 0.75, hidden=True, **F, **T))
    t.append(fn("Follow-up: random uniform draws", "mle_uniform_width",
                [round(rng.uniform(0, 7.3), 3) + 0.001 for _ in range(40)], hidden=True, **F, **T))
    return t
