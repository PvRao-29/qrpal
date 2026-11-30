import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(53)
    t = [
        fn("Even teams, best of seven", "series_win_prob", 0.5, 4, expected=0.5, **T),
        fn("A wins 60% of games, best of seven", "series_win_prob", 0.6, 4, expected=0.710208, **T),
        fn("Best of three", "series_win_prob", 0.6, 2, expected=0.648, **T),
        fn("A single game", "series_win_prob", 0.3, 1, expected=0.3, **T),
        fn("A never wins a game", "series_win_prob", 0.0, 3, expected=0.0, **T),
        fn("A always wins", "series_win_prob", 1.0, 5, expected=1.0, **T),
        fn("Follow-up: first bet, best of seven", "first_game_bet", 4, 100, expected=31.25, **F),
        fn("Follow-up: first bet, single game", "first_game_bet", 1, 100, expected=100.0, **F),
        fn("Follow-up: first bet, best of three", "first_game_bet", 2, 100, expected=50.0, **F),
        fn("Follow-up: deciding game", "bet_at", 4, 100, 3, 3, expected=100.0, **F),
        fn("Follow-up: A leads 3-0", "bet_at", 4, 100, 3, 0, expected=12.5, **F),
        fn("Follow-up: A trails 0-3", "bet_at", 4, 100, 0, 3, expected=12.5, **F),
        fn("Follow-up: A leads 2-1", "bet_at", 4, 100, 2, 1, expected=37.5, **F),
    ]
    for i in range(3):
        t.append(fn(f"Random p and length #{i + 1}", "series_win_prob", round(rng.uniform(0.05, 0.95), 3), rng.randint(2, 25), hidden=True, **T))
    for i in range(2):
        t.append(fn(f"Random first bet #{i + 1}", "first_game_bet", rng.randint(3, 25), float(rng.randint(1, 50) * 10), tag="Follow-up", hidden=True, rtol=1e-9))
    for i in range(2):
        w = rng.randint(3, 20)
        t.append(fn(f"Random score #{i + 1}", "bet_at", w, float(rng.randint(1, 50) * 10), rng.randint(0, w - 1), rng.randint(0, w - 1), tag="Follow-up", hidden=True, rtol=1e-9))
    return t
