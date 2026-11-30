import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(15)
    t = [
        fn("One positive on an 80% / 90% test", "posterior_after_tests", 0.01, 0.8, 0.9, [True], expected=8 / 107, **T),
        fn("One positive on a 99% / 99% test", "posterior_after_tests", 0.01, 0.99, 0.99, [True], expected=0.5, **T),
        fn("Two positives on a 99% / 99% test", "posterior_after_tests", 0.01, 0.99, 0.99, [True, True], expected=0.99, **T),
        fn("Rarer condition, one positive", "posterior_after_tests", 0.005, 0.99, 0.99, [True], expected=99 / 298, **T),
        fn("No results yet: the prior", "posterior_after_tests", 0.2, 0.9, 0.8, [], expected=0.2, **T),
        fn("One negative", "posterior_after_tests", 0.01, 0.8, 0.9, [False], expected=2 / 893, **T),
        fn("A positive and a negative cancel when sensitivity = specificity", "posterior_after_tests", 0.3, 0.9, 0.9, [True, False], expected=0.3, **T),
        fn("Mixed results", "posterior_after_tests", 0.1, 0.7, 0.95, [True, False, True], **T),
        fn("Follow-up: 1% prevalence, 99% / 99% test, target 95%", "positives_needed", 0.01, 0.99, 0.99, 0.95, expected=2, tag="Follow-up"),
        fn("Follow-up: 80% / 90% test, target 50%", "positives_needed", 0.01, 0.8, 0.9, 0.5, expected=3, tag="Follow-up"),
        fn("Follow-up: already above the target", "positives_needed", 0.6, 0.9, 0.9, 0.5, expected=0, tag="Follow-up"),
        fn("Follow-up: a coin-flip test tells you nothing", "positives_needed", 0.1, 0.5, 0.5, 0.9, expected=None, tag="Follow-up"),
        fn("Follow-up: prevalence 0", "positives_needed", 0.0, 0.99, 0.99, 0.5, expected=None, tag="Follow-up"),
    ]
    for i in range(3):
        prev = round(rng.uniform(0.001, 0.4), 3)
        sens = round(rng.uniform(0.55, 0.995), 3)
        spec = round(rng.uniform(0.55, 0.995), 3)
        results = [rng.random() < 0.6 for _ in range(rng.randint(2, 8))]
        t.append(fn(f"Random test and results #{i + 1}", "posterior_after_tests", prev, sens, spec, results, hidden=True, **T))
    t.append(fn("Twenty-five results", "posterior_after_tests", 0.02, 0.9, 0.85, [rng.random() < 0.5 for _ in range(25)], hidden=True, **T))
    prev = round(rng.uniform(0.001, 0.2), 3)
    sens = round(rng.uniform(0.6, 0.99), 2)
    spec = round(rng.uniform(0.6, 0.99), 2)
    t.append(fn("Follow-up: random test and target", "positives_needed", prev, sens, spec, round(rng.uniform(0.9, 0.9999), 4), tag="Follow-up", hidden=True))
    t.append(fn("Follow-up: a barely informative test", "positives_needed", 0.05, 0.52, 0.5, 0.99, tag="Follow-up", hidden=True))
    t.append(fn("Follow-up: a positive that is evidence against", "positives_needed", 0.2, 0.4, 0.45, 0.6, tag="Follow-up", hidden=True))
    return t
