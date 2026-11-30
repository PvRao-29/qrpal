import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def _case(rng):
    """Random barriers and volatility; the drift is chosen so that 2 mu (a + b) / sigma^2 lands between 0.3 and 6
    in absolute value, which keeps both exit probabilities away from 0 and 1."""
    a, b = round(rng.uniform(0.5, 4), 2), round(rng.uniform(0.5, 4), 2)
    sigma = round(rng.uniform(0.3, 2), 2)
    u = rng.uniform(0.3, 6) * rng.choice([-1, 1])
    return a, b, round(u * sigma ** 2 / (2 * (a + b)), 4), sigma


def _max_case(rng):
    """Level placed between 0.3 and 3 standard deviations of the end point, so the answer is not a far-tail value."""
    t, sigma = round(rng.uniform(0.25, 4), 2), round(rng.uniform(0.3, 2), 2)
    return round(rng.uniform(0.3, 3) * sigma * t ** 0.5, 2), t, sigma


def tests():
    rng = random.Random(54)
    return [
        fn("No drift", "prob_hit_upper", 1.0, 3.0, 0.0, 2.0, expected=0.75, **T),
        # symmetric barriers: P = 1 / (1 + e^-1) and E[T] = 2 tanh(1/2); the other drifted pins come from the
        # closed forms evaluated in 80-digit decimal arithmetic and agree with a fine lattice-walk limit
        fn("Symmetric barriers, upward drift", "prob_hit_upper", 1.0, 1.0, 0.5, 1.0, expected=0.7310585786300049, **T),
        fn("Downward drift", "prob_hit_upper", 2.0, 1.0, -0.3, 0.8, expected=0.09926140995956205, **T),
        fn("Drift of 1e-9 with a far upper barrier", "prob_hit_upper", 50.0, 1.0, 1e-9, 1.0,
           expected=0.019607844117647075, **T),
        fn("Exit time, no drift", "expected_exit_time", 1.0, 3.0, 0.0, 2.0, expected=0.75, **T),
        fn("Exit time, symmetric barriers, upward drift", "expected_exit_time", 1.0, 1.0, 0.5, 1.0,
           expected=0.9242343145200195, **T),
        fn("Exit time, downward drift", "expected_exit_time", 2.0, 1.0, -0.3, 0.8, expected=2.3407192337377127, **T),
        fn("Exit time, strong drift: distance over speed", "expected_exit_time", 1.0, 2.0, 5.0, 0.5, expected=0.2, **T),
        fn("Exit time, drift of 1e-13", "expected_exit_time", 2.0, 3.0, 1e-13, 0.5, expected=23.9999999999968, **T),
        # 2 (1 - Phi(1)) and 2 (1 - Phi(2)): one minus the 68.27% and 95.45% of the normal distribution
        fn("Follow-up: one standard deviation", "prob_max_exceeds", 1.0, 1.0, 1.0, expected=0.3173105078629141, **F),
        fn("Follow-up: two standard deviations", "prob_max_exceeds", 2.0, 1.0, 1.0, expected=0.04550026389635843, **F),
        fn("Follow-up: only a / (sigma sqrt(t)) matters", "prob_max_exceeds", 3.0, 9.0, 1.0,
           expected=0.3173105078629141, **F),
        fn("Random exit side #1", "prob_hit_upper", *_case(rng), hidden=True, **T),
        fn("Random exit side #2", "prob_hit_upper", *_case(rng), hidden=True, **T),
        fn("Exit side, drift of 2e-14", "prob_hit_upper", 1.5, 0.5, 2e-14, 0.8, expected=0.2500000000000117,
           hidden=True, **T),
        fn("Random exit time #1", "expected_exit_time", *_case(rng), hidden=True, **T),
        fn("Random exit time #2", "expected_exit_time", *_case(rng), hidden=True, **T),
        fn("Exit time, drift of -3e-14", "expected_exit_time", 1.5, 0.5, -3e-14, 0.8, expected=1.1718749999999816,
           hidden=True, **T),
        fn("Random maximum #1", "prob_max_exceeds", *_max_case(rng), hidden=True, **F),
        fn("Random maximum #2", "prob_max_exceeds", *_max_case(rng), hidden=True, **F),
    ]
