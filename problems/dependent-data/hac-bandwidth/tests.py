import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-12}
TREND = [1, 2, 3, 4, 5]


def _ar1(rng, n, phi, sd=1.0, digits=4):
    x, out = rng.gauss(0, sd / math.sqrt(1 - phi * phi)), []
    for _ in range(n):
        x = phi * x + rng.gauss(0, sd)
        out.append(round(x, digits))
    return out


def _ma1(rng, n, theta, sd=1.0):
    e0, out = rng.gauss(0, sd), []
    for _ in range(n):
        e = rng.gauss(0, sd)
        out.append(round(e + theta * e0, 4))
        e0 = e
    return out


def tests():
    rng = random.Random(8504)
    ar5 = _ar1(rng, 300, 0.5)
    ar9 = _ar1(rng, 400, 0.9)
    neg = _ar1(rng, 250, -0.6)
    ma = _ma1(rng, 200, 0.7)
    rets = [round(0.0004 + 0.01 * x, 6) for x in _ar1(rng, 252, 0.1)]
    small = [0.3, -0.1, 0.4, 0.2, -0.5, 0.1, 0.6, -0.2]
    t = [
        # g = (2, 0.8, -0.2, -0.8, -0.8) for the trend
        fn("Bartlett, S = 2: one lag at weight 1/2", "hac_lrv", TREND, "bartlett", 2, expected=2.8, **T),
        fn("Parzen, S = 2: one lag at weight 1/4", "hac_lrv", TREND, "parzen", 2, expected=2.4, **T),
        fn("Bartlett, S = 4", "hac_lrv", TREND, "bartlett", 4, expected=2.6, **T),
        fn("Bartlett, S = 1: no lags at all", "hac_lrv", TREND, "bartlett", 1, expected=2.0, **T),
        fn("QS uses every lag", "hac_lrv", TREND, "qs", 2, **T),
        fn("Non-integer bandwidth", "hac_lrv", small, "parzen", 3.7, **T),
        fn("Constant series", "hac_lrv", [3, 3, 3, 3], "qs", 2.5, expected=0.0, **T),
        fn("Andrews, Bartlett, trend", "andrews_bandwidth", TREND, "bartlett", expected=1.1447 * 28.8 ** (1 / 3), **T),
        # rho = 2/3: alpha(2) = 4 (4/9) / (1/3)^4 = 144
        fn("Andrews, Parzen, trend", "andrews_bandwidth", TREND, "parzen", expected=2.6614 * 720 ** 0.2, **T),
        fn("Andrews, QS, trend", "andrews_bandwidth", TREND, "qs", expected=1.3221 * 720 ** 0.2, **T),
        fn("Andrews, no lag-1 correlation", "andrews_bandwidth", [0, 0, 2, 1, 2], "bartlett", expected=0.0, **T),
        fn("Andrews, too short", "andrews_bandwidth", [1, 2], "bartlett", expected=None),
        fn("Andrews, constant", "andrews_bandwidth", [2, 2, 2, 2], "qs", expected=None),
        fn("Andrews, a short return series", "andrews_bandwidth", small, "qs", **T),
        fn("AR(0.5), Bartlett at its Andrews bandwidth", "hac_lrv", ar5, "bartlett", 5.3, hidden=True, **T),
        fn("AR(0.9), QS, wide bandwidth", "hac_lrv", ar9, "qs", 31.4, hidden=True, **T),
        fn("Mean-reverting, Parzen", "hac_lrv", neg, "parzen", 4.2, hidden=True, **T),
        fn("Andrews on AR(0.5), Bartlett", "andrews_bandwidth", ar5, "bartlett", hidden=True, **T),
        fn("Andrews on AR(0.9), QS", "andrews_bandwidth", ar9, "qs", hidden=True, **T),
        fn("Andrews on a mean-reverting series, Parzen", "andrews_bandwidth", neg, "parzen", hidden=True, **T),
        fn("Andrews on an MA(1), Bartlett", "andrews_bandwidth", ma, "bartlett", hidden=True, **T),
    ]
    t += [
        fn("Follow-up: automatic SE, trend, Bartlett", "hac_auto_se", TREND, "bartlett", **F),
        fn("Follow-up: automatic SE with S = 0 is the i.i.d. one", "hac_auto_se", [0, 0, 2, 1, 2], "parzen", expected=0.4, **F),
        fn("Follow-up: automatic SE, too short", "hac_auto_se", [1.0, 2.0], "qs", expected=None, tag="Follow-up"),
        fn("Follow-up: automatic SE, short returns, QS", "hac_auto_se", small, "qs", **F),
        fn("Follow-up: daily returns, Bartlett", "hac_auto_se", rets, "bartlett", hidden=True, **F),
        fn("Follow-up: AR(0.9), Parzen", "hac_auto_se", ar9, "parzen", hidden=True, **F),
        fn("Follow-up: AR(0.5), QS", "hac_auto_se", ar5, "qs", hidden=True, **F),
        fn("Follow-up: MA(1), QS", "hac_auto_se", ma, "qs", hidden=True, **F),
        fn("Follow-up: mean-reverting, Bartlett", "hac_auto_se", neg, "bartlett", hidden=True, **F),
    ]
    return t
