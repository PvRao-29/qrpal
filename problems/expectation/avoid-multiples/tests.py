from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}

# should_stop positions were drawn with a seeded RNG and then filtered with exact arithmetic: at every position
# used here the two choices differ by at least 0.3 in expected payout, so float solutions are safe.
HIDDEN_POSITIONS = [
    (6, 17), (20, 55), (20, 57), (40, 158), (40, 159), (30, 145), (32, 63), (36, 172),
    (25, 999999997), (17, 123456789),
]


def tests():
    t = [
        fn("m = 6", "game_value", 6, expected=7.221451623108286812, **T),
        fn("m = 7", "game_value", 7, expected=8.585032818442838864, **T),
        fn("m = 10", "game_value", 10, expected=162331123011053862884431 / 12281884428929630994432, **T),
        fn("m = 12", "game_value", 12, expected=16.27534383168068736, **T),
        fn("m = 20", "game_value", 20, expected=28.75912955252540060, **T),
        fn("Follow-up: m = 10, a free roll at 3", "should_stop", 10, 3, expected=False, **F),
        fn("Follow-up: m = 10, stop at 24", "should_stop", 10, 24, expected=True, **F),
        fn("Follow-up: m = 10, but roll at 27", "should_stop", 10, 27, expected=False, **F),
        fn("Follow-up: m = 10, 33 is out of reach of 40", "should_stop", 10, 33, expected=False, **F),
        fn("Follow-up: m = 10, stop at 34", "should_stop", 10, 34, expected=True, **F),
        fn("Follow-up: a huge total, next multiple out of reach", "should_stop", 10, 1000003, expected=False, **F),
        fn("m = 8", "game_value", 8, expected=10.12982919499704393, hidden=True, **T),
        fn("m = 13", "game_value", 13, expected=17.90549414976900364, hidden=True, **T),
        fn("m = 19", "game_value", 19, expected=27.21360753502956739, hidden=True, **T),
        fn("m = 27", "game_value", 27, hidden=True, **T),
        fn("m = 40", "game_value", 40, hidden=True, **T),
    ]
    for m, total in HIDDEN_POSITIONS:
        t.append(fn(f"Position m = {m}, total = {total}", "should_stop", m, total, hidden=True, **F))
    return t
