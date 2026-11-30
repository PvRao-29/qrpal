import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(36)

    def short():                                 # short board, clear bias
        n = rng.randint(3, 30)
        return rng.randint(1, n - 1), n, round(rng.uniform(0.3, 0.7), 3)

    def long():                                  # long board, close to fair, so the answer stays away from 0 and 1
        n = rng.randint(50, 100)
        return rng.randint(1, n - 1), n, round(rng.uniform(0.47, 0.53), 4)

    return [
        fn("1 unit against 2, p = 2/3", "win_prob", 1, 3, 2 / 3, expected=4 / 7, **T),
        fn("12 tokens each, p = 9/14", "win_prob", 12, 24, 9 / 14, expected=282429536481 / 282673677106, **T),
        fn("Fair walk from 17 on 0..100", "win_prob", 17, 100, 0.5, expected=0.17, **T),
        fn("A 45% game from the middle", "win_prob", 5, 10, 0.45, expected=59049 / 220100, **T),
        fn("A 50.1% game on a long board", "win_prob", 40, 100, 0.501, expected=0.44848414564397554, **T),
        fn("p = 0: every step is down", "win_prob", 4, 9, 0.0, expected=0.0, **T),
        fn("Starts at n: already won", "win_prob", 10, 10, 0.3, expected=1.0, **T),
        fn("Follow-up: fair walk from 17 on 0..100", "expected_duration", 17, 100, 0.5, expected=1411.0, **F),
        fn("Follow-up: 1 unit against 2, p = 2/3", "expected_duration", 1, 3, 2 / 3, expected=15 / 7, **F),
        fn("Follow-up: p = 1 walks straight up", "expected_duration", 4, 9, 1.0, expected=5.0, **F),
        fn("Follow-up: starts on a barrier", "expected_duration", 0, 10, 0.6, expected=0.0, **F),
        # pinned from exact rational arithmetic on the float 0.5 + 1e-9; the fair answer 99 is off by 6.5e-8 relative
        fn("Follow-up: p a hair above 1/2 (cancellation)", "expected_duration", 99, 100, 0.5 + 1e-9,
           expected=98.99999353200018, **F),
        fn("Random short board #1", "win_prob", *short(), hidden=True, **T),
        fn("Random short board #2", "win_prob", *short(), hidden=True, **T),
        fn("Random long board", "win_prob", *long(), hidden=True, **T),
        fn("Nearly fair walk", "win_prob", 30, 90, 0.5 - 2e-6, hidden=True, expected=0.3332533365341008, **T),
        fn("Random short duration", "expected_duration", *short(), hidden=True, **F),
        fn("Random long duration", "expected_duration", *long(), hidden=True, **F),
        fn("Nearly fair duration #1", "expected_duration", 1, 80, 0.5 - 2e-9, hidden=True,
           expected=78.99999178399997, **F),
        fn("Nearly fair duration #2", "expected_duration", 60, 90, 0.5 + 3e-6, hidden=True,
           expected=1799.8919611450985, **F),
    ]
