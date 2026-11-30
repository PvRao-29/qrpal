import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}
B = {"tag": "Follow-up"}


def tests():
    rng = random.Random(37)

    def dyadic():
        m = rng.randint(30, 50)
        return rng.randint(1, 2 ** m - 1) / 2 ** m, round(rng.uniform(0.05, 0.49), 3)

    t = [
        fn("Half the goal: all in once", "bold_play_success", 0.5, 0.4, expected=0.4, **T),
        fn("Three quarters of the goal", "bold_play_success", 0.75, 0.4, expected=0.64, **T),
        fn("Five eighths of the goal", "bold_play_success", 0.625, 0.4, expected=62 / 125, **T),
        fn("A fair game returns x", "bold_play_success", 0.7109375, 0.5, expected=0.7109375, **T),
        fn("Random fortune, 30 to 50 digits", "bold_play_success", *dyadic(), hidden=True, **T),
        fn("Fifty 1-digits: one bet short of the goal, again and again", "bold_play_success", 1 - 2 ** -50, 0.3,
           expected=1 - 0.7 ** 50, hidden=True, **T),
        fn("Follow-up: one unit of three", "bold_play_units", 1, 3, 0.4, expected=4 / 19, **F),
        fn("Follow-up: twenty dollars to forty on red", "bold_play_units", 20, 40, 18 / 38, expected=9 / 19, **F),
        fn("Follow-up: broke already", "bold_play_units", 0, 5, 0.4, expected=0.0, **F),
        fn("Follow-up: fair game, units", "bold_play_units", 7, 1000, 0.5, expected=0.007, hidden=True, **F),
        fn("Follow-up: a favourable game", "bold_play_units", rng.randint(1, 99), rng.randint(100, 10 ** 4),
           round(rng.uniform(0.55, 0.9), 3), hidden=True, **F),
        fn("Follow-up: timid, twenty dollars to forty", "timid_play_success", 20, 40, 18 / 38,
           expected=1 / (1 + (10 / 9) ** 20), **F),
        fn("Follow-up: timid, random", "timid_play_success", rng.randint(1, 60), rng.randint(61, 200),
           round(rng.uniform(0.45, 0.499), 3), hidden=True, **F),
        fn("Follow-up: bold beats timid on red", "bold_beats_timid", 20, 40, 18 / 38, expected=True, **B),
        fn("Follow-up: three units, the strategies coincide", "bold_beats_timid", 1, 3, 0.4, expected=False, **B),
        fn("Follow-up: a favourable game reverses it", "bold_beats_timid", 3, 10, 0.6, expected=False, hidden=True, **B),
    ]
    n = rng.randint(4, 200)
    t.append(fn("Follow-up: random subfair game", "bold_beats_timid", rng.randint(1, n - 1), n, round(rng.uniform(0.2, 0.48), 3),
                expected=True, hidden=True, **B))
    # large goals last; 2^19 - 1 and 2^17 - 1 give k/n long runs of 1-digits, so 53 binary digits are not enough.
    # Pinned from the digit series of k/n by exact long division (4000 digits, 50-digit Decimal arithmetic).
    t += [
        fn("Follow-up: one unit short of a Mersenne-prime goal", "bold_play_units", 524286, 524287, 0.05,
           expected=0.615000022276805, hidden=True, **F),
        fn("Follow-up: one unit short of 2^17 - 1", "bold_play_units", 131070, 131071, 0.03,
           expected=0.3929881792841015, hidden=True, **F),
    ]
    n = rng.randint(10 ** 5, 10 ** 6)
    t.append(fn("Follow-up: large random goal", "bold_play_units", rng.randint(1, n - 1), n, round(rng.uniform(0.05, 0.45), 3),
                hidden=True, **F))
    return t
