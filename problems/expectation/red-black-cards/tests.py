import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-9}


def tests():
    rng = random.Random(52)
    t = [
        fn("One of each", "card_game_value", 1, 1, expected=0.5, **T),
        fn("Two of each", "card_game_value", 2, 2, expected=2 / 3, **T),
        fn("Only red cards", "card_game_value", 3, 0, expected=3.0, **T),
        fn("Only black cards", "card_game_value", 0, 5, expected=0.0, **T),
        fn("One red among two black: not worth starting", "card_game_value", 1, 2, expected=0.0, **T),
        fn("Two red, three black", "card_game_value", 2, 3, expected=0.2, **T),
        fn("A standard deck", "card_game_value", 26, 26, expected=41984711742427 / 15997372030584, **T),
        fn("Four extra red cards", "card_game_value", 30, 26, expected=55889122947327 / 9590834609104, **T),
        fn("Follow-up: one of each", "next_card_bet_value", 1, 1, expected=0.0, **F),
        fn("Follow-up: two red, one black", "next_card_bet_value", 2, 1, expected=1 / 3, **F),
        fn("Follow-up: a standard deck", "next_card_bet_value", 26, 26, expected=0.0, **F),
    ]
    t.append(fn("Three of each", "card_game_value", 3, 3, expected=17 / 20, hidden=True, **T))
    for i in range(2):
        n = rng.randint(5, 120)
        t.append(fn(f"Random balanced deck #{i + 1}", "card_game_value", n, n, hidden=True, **T))
    for i in range(2):
        r = rng.randint(5, 150)
        t.append(fn(f"Random unbalanced deck #{i + 1}", "card_game_value", r, max(0, r + rng.randint(-8, 8)), hidden=True, **T))
    t.append(fn("Black-heavy deck that is still worth playing", "card_game_value", 60, 66, hidden=True, **T))
    t.append(fn("Largest deck", "card_game_value", 250, 250, hidden=True, **T))
    lo, hi = rng.randint(1, 40), rng.randint(41, 90)
    t.append(fn("Random bet on a red-heavy deck", "next_card_bet_value", hi, lo, hidden=True, **F))
    lo, hi = rng.randint(1, 40), rng.randint(41, 90)
    t.append(fn("Random bet on a black-heavy deck", "next_card_bet_value", lo, hi, hidden=True, **F))
    return t


def scale(n):
    return fn(f"n={n}", "card_game_value", n, n)


SCALE = {"sizes": [50, 100, 200, 400, 800], "label": "n = red = black", "per_op": False}
