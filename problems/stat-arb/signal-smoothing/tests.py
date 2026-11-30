import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
FU = {"tag": "Follow-up"}


def tests():
    rng = random.Random(9514)
    t = [
        fn("Worked example: IC retained", "ema_ic_retained", 0.5, 0.5, expected=math.sqrt(0.8), **T),
        fn("Worked example: autocorrelation", "ema_autocorr", 0.5, 0.5, expected=0.8, **T),
        fn("Worked example: turnover", "ema_turnover_ratio", 0.5, 0.5, expected=math.sqrt(0.4), **T),
        fn("No smoothing keeps everything", "ema_ic_retained", 0.7, 0.0, expected=1.0, **T),
        fn("No smoothing: same turnover", "ema_turnover_ratio", 0.7, 0.0, expected=1.0, **T),
        fn("No smoothing: same autocorrelation", "ema_autocorr", 0.7, 0.0, expected=0.7, **T),
        fn("White-noise signal", "ema_ic_retained", 0.0, 0.5, expected=math.sqrt(0.75), **T),
        fn("White-noise signal: turnover", "ema_turnover_ratio", 0.0, 0.5, expected=math.sqrt(0.5), **T),
        fn("A persistent signal, heavy smoothing", "ema_ic_retained", 0.9, 0.8, **T),
        fn("A persistent signal, heavy smoothing: turnover", "ema_turnover_ratio", 0.9, 0.8, **T),
        fn("A signal that flips sign each day", "ema_autocorr", -0.5, 0.6, **T),
        fn("Very persistent signal, very heavy smoothing", "ema_ic_retained", 0.999, 0.999, **T),
        fn("Very persistent signal: turnover", "ema_turnover_ratio", 0.999, 0.999, **T),
    ]
    for i in range(5):
        rho, lam = round(rng.uniform(-0.8, 0.995), 4), round(rng.uniform(0.0, 0.99), 4)
        t.append(fn(f"IC retained, hidden #{i + 1}", "ema_ic_retained", rho, lam, hidden=True, **T))
        t.append(fn(f"Turnover, hidden #{i + 1}", "ema_turnover_ratio", rho, lam, hidden=True, **T))
        t.append(fn(f"Autocorrelation, hidden #{i + 1}", "ema_autocorr", rho, lam, hidden=True, **T))
    t += [
        fn("Follow-up: halve the turnover of a white-noise signal", "lambda_for_turnover", 0.0, 0.5, expected=0.75, **FU, **T),
        fn("Follow-up: the worked example backwards", "lambda_for_turnover", 0.5, math.sqrt(0.4), expected=0.5, **FU, **T),
        fn("Follow-up: no change needs no smoothing", "lambda_for_turnover", 0.9, 1.0, expected=0.0, **FU, **T),
        fn("Follow-up: an EMA cannot raise turnover", "lambda_for_turnover", 0.9, 1.2, expected=None, **FU),
        fn("Follow-up: a persistent signal", "lambda_for_turnover", 0.95, 0.3, **FU, **T),
        fn("Follow-up: hidden #1", "lambda_for_turnover", 0.98, 0.15, hidden=True, **FU, **T),
        fn("Follow-up: hidden #2", "lambda_for_turnover", -0.3, 0.7, hidden=True, **FU, **T),
    ]
    return t
