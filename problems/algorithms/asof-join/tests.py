import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}

QT = [10, 20, 35]
QV = [100.0, 100.5, 101.0]
TT = [5, 10, 19, 20, 34, 99]


def _market(rng, n_quotes, n_trades, span):
    """Strictly increasing quote times, non-decreasing trade times (repeats allowed), two-decimal mid prices."""
    quote_times = sorted(rng.sample(range(span), n_quotes))
    mid, quote_values = 100.0, []
    for _ in range(n_quotes):
        mid += rng.choice([-0.01, 0.0, 0.01])
        quote_values.append(round(mid, 2))
    trade_times = sorted(rng.randrange(span + span // 10) for _ in range(n_trades))
    return trade_times, quote_times, quote_values


def tests():
    rng = random.Random(707)
    heavy = []    # the large timing tests go last, so a slow solution still gets a verdict on the rest
    t = [
        fn("Statement example", "asof_join", TT, QT, QV, expected=[None, 100.0, 100.0, 100.5, 100.5, 101.0], **T),
        fn("A quote stamped exactly at the trade counts", "asof_join", [7], [3, 7, 9], [1.0, 2.0, 3.0],
           expected=[2.0], **T),
        fn("Several trades on one quote, and trades at the same time", "asof_join", [4, 4, 5, 6, 6], [2, 8],
           [50.0, 51.0], expected=[50.0, 50.0, 50.0, 50.0, 50.0], **T),
        fn("Every trade is before the first quote", "asof_join", [1, 2, 3], [10, 11], [9.0, 9.5],
           expected=[None, None, None]),
        fn("Every trade is after the last quote", "asof_join", [50, 60], [10, 11], [9.0, 9.5], expected=[9.5, 9.5], **T),
        fn("No quotes at all", "asof_join", [1, 2], [], [], expected=[None, None]),
        fn("No trades", "asof_join", [], [1, 2], [3.0, 4.0], expected=[]),
    ]
    for i, (m, n, span) in enumerate([(30, 40, 200), (2000, 3000, 50000)]):
        t.append(fn(f"Random session #{i + 1}", "asof_join", *_market(rng, m, n, span), hidden=True, **T))
    t.append(fn("Many more trades than quotes", "asof_join", *_market(rng, 50, 5000, 100000), hidden=True, **T))
    heavy.append(fn("A full day: 150,000 trades against 150,000 quotes (needs one pass)", "asof_join",
                *_market(rng, 150000, 150000, 3000000), hidden=True, **T))

    t += [
        fn("Follow-up: statement example", "asof_join_tolerance", TT, QT, QV, 9,
           expected=[None, 100.0, 100.0, 100.5, None, None], **F, **T),
        fn("Follow-up: a quote exactly max_age old is still good", "asof_join_tolerance", [15, 16], [5], [7.0], 10,
           expected=[7.0, None], **F, **T),
        fn("Follow-up: max_age of zero keeps only same-timestamp quotes", "asof_join_tolerance", [10, 11, 20], QT, QV, 0,
           expected=[100.0, None, 100.5], **F, **T),
        fn("Follow-up: a stale quote is not replaced by an older or a later one", "asof_join_tolerance",
           [30], [10, 12, 31], [1.0, 2.0, 3.0], 5, expected=[None], **F),
        fn("Follow-up: a huge max_age is the plain join", "asof_join_tolerance", TT, QT, QV, 10**9,
           expected=[None, 100.0, 100.0, 100.5, 100.5, 101.0], **F, **T),
    ]
    for i, (m, n, span, age) in enumerate([(40, 60, 400, 6), (3000, 3000, 90000, 25)]):
        t.append(fn(f"Follow-up: random session #{i + 1}", "asof_join_tolerance", *_market(rng, m, n, span), age,
                    hidden=True, **F, **T))
    heavy.append(fn("Follow-up: a full day with a tolerance (needs one pass)", "asof_join_tolerance",
                *_market(rng, 100000, 100000, 2000000), 15, hidden=True, **F, **T))
    return t + heavy


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "asof_join", *_market(rng, n, n, 20 * n))


# max_single: the profiler stops growing n once a single run takes this many seconds, so a solution in a worse
# complexity class is cut off after a few sizes instead of running into the time limit.
SCALE = {"sizes": [1000, 2000, 4000, 8000, 16000, 32000, 64000], "label": "n = number of trades = number of quotes",
         "per_op": False, "max_single": 0.25}
