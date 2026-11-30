import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-9}

PX = [100, 102, 101, 104, 103]
SIG = [0.7, 0.2, -1.5, 0.4]
# a signal that is the price change of its own period: it "predicts" perfectly with lag 0
MOM_PX = [100, 101, 103, 102, 104, 103, 105]
MOM_SIG = [1, 2, -1, 2, -1, 2]


def _out(pnl, total, turnover, trades, mdd, sharpe):
    return {"pnl": pnl, "total": total, "turnover": turnover, "trades": trades, "max_drawdown": mdd, "sharpe": sharpe}


def _path(rng, n, start, vol):
    px, p = [], start
    for _ in range(n + 1):
        px.append(round(p, 2))
        p = max(1.0, p * (1 + rng.gauss(0.0002, vol)))
    return px


def _signal(rng, n, persist, p_zero):
    """A signal that changes sign now and then, with some exact zeros (flat) mixed in."""
    out, s = [], rng.choice([-1, 1])
    for _ in range(n):
        if rng.random() > persist:
            s = -s
        out.append(0.0 if rng.random() < p_zero else round(s * abs(rng.gauss(0.0, 1.0)) + 0.01 * s, 3))
    return out


def tests():
    rng = random.Random(606)
    t = [
        # positions 0, +10, +10, -10; trades at 102 (10 units), 104 (20 units), close at 103 (10 units)
        fn("Statement example without costs", "backtest", PX, SIG, 1, 10, 0, 0.0,
           expected=_out([0.0, -10.0, 30.0, 10.0], 30.0, 4130.0, 3, 10.0, 0.4391550328268399), **T),
        # positions 0, 0, +10, +10: one entry at 101, close at 103
        fn("The same data with lag 2", "backtest", PX, SIG, 2, 10, 0, 0.0,
           expected=_out([0.0, 0.0, 30.0, -10.0], 20.0, 2040.0, 2, 10.0, 0.2886751345948129), **T),
        fn("Momentum on the previous move, lag 1", "backtest", MOM_PX, MOM_SIG, 1, 1, 0, 0.0,
           expected=_out([0.0, 2.0, -1.0, -2.0, -1.0, -2.0], -4.0, 824.0, 5, 6.0, -0.44280744277004763), **T),
        fn("The same signal with lag 0: look-ahead never loses", "backtest", MOM_PX, MOM_SIG, 0, 1, 0, 0.0,
           expected=_out([1.0, 2.0, 1.0, 2.0, 1.0, 2.0], 9.0, 1029.0, 6, 0.0, 2.7386127875258306), **T),
        # long 5 units from period 1 on: one entry at 11, one close at 14
        fn("Holding is not trading", "backtest", [10, 11, 12, 13, 14], [1, 1, 1, 1], 1, 5, 0, 0.0,
           expected=_out([0.0, 5.0, 5.0, 5.0], 15.0, 125.0, 2, 0.0, 1.5), **T),
        # positions +2, 0, -2, -2 (lag 0); trades at 50, 52, 51 and the close at 47, 2 units each: 100 + 104 + 102 + 94
        fn("A zero signal means flat", "backtest", [50, 52, 51, 49, 47], [3.0, 0.0, -0.5, -2.0], 0, 2, 0, 0.0,
           expected=_out([4.0, 0.0, 4.0, 4.0], 12.0, 400.0, 4, 0.0, 1.5), **T),
        fn("The signal goes flat before the end: nothing to close", "backtest", [20, 21, 23, 22, 22], [1, 0, 0, 5], 1, 3,
           0, 0.0, expected=_out([0.0, 6.0, 0.0, 0.0], 6.0, 132.0, 2, 0.0, 0.5), **T),
        fn("A constant PnL has no Sharpe ratio", "backtest", [100, 101, 102, 103], [1, 1, 1], 0, 4, 0, 0.0,
           expected=_out([4.0, 4.0, 4.0], 12.0, 812.0, 2, 0.0, None), **T),
        fn("The lag is longer than the record", "backtest", [10, 12, 11], [1, -1], 5, 7, 0, 0.0,
           expected=_out([0.0, 0.0], 0.0, 0.0, 0, 0.0, None), **T),
        fn("One period", "backtest", [40, 38], [-2.5], 0, 10, 0, 0.0,
           expected=_out([20.0], 20.0, 780.0, 2, 0.0, None), **T),
        # long from the first period (lag 0), which loses 5: cumulative -5, -1, 4, so the fall is from the starting 0
        fn("The starting zero is a peak", "backtest", [100, 95, 99, 104], [1, 1, 1], 0, 1, 0, 0.0,
           expected=_out([-5.0, 4.0, 5.0], 4.0, 204.0, 2, 5.0, 0.24209101306752095), **T),
        fn("One price, no periods", "backtest", [100], [], 1, 10, 0, 0.0,
           expected=_out([], 0.0, 0.0, 0, 0.0, None), **T),
    ]
    for i, (n, lag, m) in enumerate([(30, 1, 10), (60, 0, 1), (120, 2, 25), (250, 1, 100), (40, 3, 2.5)]):
        t.append(fn(f"Random path, no costs #{i + 1} (lag {lag})", "backtest", _path(rng, n, 100.0, 0.02),
                    _signal(rng, n, 0.7, 0.1), lag, m, 0, 0.0, hidden=True, **T))

    # loses in the first period, then climbs: the deepest fall is the one below the starting zero
    t.append(fn("An early loss, then a long climb", "backtest", [100, 97, 99, 102, 104, 103, 107, 110], [1] * 7, 0, 3, 0,
                0.0, hidden=True, **T))

    t += [
        fn("Follow-up: statement example", "backtest", PX, SIG, 1, 10, 10, 1.0,
           expected=_out([0.0, -12.02, 30.0, 4.89], 22.87, 4130.0, 3, 12.02, 0.3234076547155586), **F),
        # positions 0, 0, +10, +10; entry at 101: 1.01 + 1; close at 103: 1.03 + 1
        fn("Follow-up: statement data, lag 2", "backtest", PX, SIG, 2, 10, 10, 1.0,
           expected=_out([0.0, 0.0, 27.99, -12.03], 15.96, 2040.0, 2, 12.03, 0.23504764120766933), **F),
        # long 5 from period 1: entry cost 5 * 11 * 0.002 + 2 = 2.11, close cost 5 * 14 * 0.002 + 2 = 2.14
        fn("Follow-up: holding costs nothing, entering and leaving do", "backtest", [10, 11, 12, 13, 14], [1, 1, 1, 1],
           1, 5, 20, 2.0, expected=_out([0.0, 2.89, 5.0, 2.86], 10.75, 125.0, 2, 0.0, 1.309233460774735), **F),
        # +1, -1, +1 with lag 0: trades at 100 (1), 110 (2), 99 (2), close at 110 (1); 100 bps of each notional
        fn("Follow-up: proportional costs use the price of each trade", "backtest", [100, 110, 99, 110], [1, -1, 1], 0,
           1, 100, 0.0, expected=_out([9.0, 8.8, 7.92], 25.72, 628.0, 4, 0.0, 14.921243615708127), **F),
        # the same flips with only a fixed cost: 4 trades, a flip is one trade
        fn("Follow-up: a flip is one trade", "backtest", [100, 110, 99, 110], [1, -1, 1], 0, 1, 0, 0.5,
           expected=_out([9.5, 10.5, 10.0], 30.0, 628.0, 4, 0.0, 20.0), **F),
        fn("Follow-up: momentum with costs", "backtest", MOM_PX, MOM_SIG, 1, 1, 50, 0.1, **F),
        fn("Follow-up: costs can turn a look-ahead profit around", "backtest", MOM_PX, MOM_SIG, 0, 1, 150, 0.0, **F),
        fn("Follow-up: no trades, no costs", "backtest", [10, 12, 11], [1, -1], 5, 7, 25, 3.0,
           expected=_out([0.0, 0.0], 0.0, 0.0, 0, 0.0, None), **F),
    ]
    cases = [(30, 1, 10, 5, 0.0), (80, 1, 100, 0, 2.5), (150, 2, 25, 12.5, 1.0), (300, 0, 1, 20, 0.05),
             (60, 3, 2.5, 100, 0.0), (500, 1, 50, 2, 0.75)]
    for i, (n, lag, m, bps, fixed) in enumerate(cases):
        t.append(fn(f"Follow-up: random path with costs #{i + 1} (lag {lag})", "backtest",
                    _path(rng, n, rng.choice([20.0, 100.0, 850.0]), 0.02), _signal(rng, n, 0.75, 0.1), lag, m, bps,
                    fixed, hidden=True, **F))
    t.append(fn("Follow-up: an early loss with costs", "backtest", [50, 48.5, 49.5, 51, 52, 51.5, 53.5, 55], [2] * 7, 0, 6,
                10, 0.25, hidden=True, **F))
    t.append(fn("Follow-up: a persistent signal, long holds", "backtest", _path(rng, 200, 60.0, 0.015),
                _signal(rng, 200, 0.97, 0.0), 1, 40, 8, 1.5, hidden=True, **F))
    t.append(fn("Follow-up: twenty thousand periods", "backtest", _path(rng, 20000, 100.0, 0.01),
                _signal(rng, 20000, 0.8, 0.05), 1, 10, 3, 0.2, hidden=True, **F))
    return t
