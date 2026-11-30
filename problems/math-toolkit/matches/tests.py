import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(105)
    t = [
        fn("Nothing to place", "derangements", 0, expected=1),
        fn("One letter always matches", "derangements", 1, expected=0),
        fn("Two letters", "derangements", 2, expected=1),
        fn("Three letters", "derangements", 3, expected=2),
        fn("Four letters", "derangements", 4, expected=9),
        fn("Ten letters", "derangements", 10, expected=1334961),
        fn("No match, one letter", "prob_no_match", 1, expected=0.0, **T),
        fn("No match, three letters", "prob_no_match", 3, expected=1 / 3, **T),
        fn("No match, four letters", "prob_no_match", 4, expected=0.375, **T),
        # four letters: exactly 1, 2, 3, 4 out of place happens in 0, 6, 8, 9 of the 24 assignments
        fn("Four letters, three matches (one out of place)", "prob_exactly_k_matches", 4, 3, expected=0.0, **T),
        fn("Four letters, two matches", "prob_exactly_k_matches", 4, 2, expected=6 / 24, **T),
        fn("Four letters, one match", "prob_exactly_k_matches", 4, 1, expected=8 / 24, **T),
        fn("Four letters, no match", "prob_exactly_k_matches", 4, 0, expected=9 / 24, **T),
        fn("Four letters, all match", "prob_exactly_k_matches", 4, 4, expected=1 / 24, **T),
    ]
    t.append(fn("Random n, exact count", "derangements", rng.randint(11, 20), hidden=True))
    t.append(fn("A large exact count", "derangements", 120, hidden=True))
    for i in range(2):
        t.append(fn(f"No match, random small n #{i + 1}", "prob_no_match", rng.randint(5, 9), hidden=True, **T))
    t.append(fn("No match, many letters", "prob_no_match", 150, hidden=True, **T))
    for i in range(3):
        n = rng.randint(5, 12)
        t.append(fn(f"Random n and k #{i + 1}", "prob_exactly_k_matches", n, rng.randint(0, n - 2), hidden=True, **T))

    t += [
        fn("Follow-up: mean, one letter", "expected_matches", 1, expected=1.0, **T, **F),
        fn("Follow-up: mean, four letters", "expected_matches", 4, expected=1.0, **T, **F),
        fn("Follow-up: variance, one letter", "variance_matches", 1, expected=0.0, **T, **F),
        fn("Follow-up: variance, two letters", "variance_matches", 2, expected=1.0, **T, **F),
        fn("Follow-up: variance, four letters", "variance_matches", 4, expected=1.0, **T, **F),
    ]
    t.append(fn("Follow-up: mean, random n", "expected_matches", rng.randint(20, 150), hidden=True, **T, **F))
    t.append(fn("Follow-up: variance, random n", "variance_matches", rng.randint(20, 150), hidden=True, **T, **F))
    t.append(fn("Follow-up: variance, smallest case again", "variance_matches", 1, hidden=True, **T, **F))
    t.append(fn("Follow-up: variance, three letters", "variance_matches", 3, hidden=True, **T, **F))
    return t
