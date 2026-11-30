"""Regression to the mean.

The population least-squares line has slope Cov(X, Y) / Var(X) = rho * sy / sx and passes through (mx, my):

    predict = my + rho * (sy / sx) * (x - mx)

Divide by sy and write z = (x - mx) / sx: the predicted z-score of Y is rho * z. Since |rho| <= 1 the prediction
is closer to the mean (in standard units) than the observation was.

Bivariate normal: Y's z-score given X's z-score z is N(rho * z, 1 - rho^2). The residual variance is the
unexplained fraction 1 - R^2 = 1 - rho^2 of Var(Y). So

    P(Y > my | z) = P(N(rho z, 1 - rho^2) > 0) = Phi(rho z / sqrt(1 - rho^2)).

With |rho| = 1 there is no scatter: Y's z-score is exactly rho * z, so the probability is 1 or 0 by the sign of
rho * z, and the case z = 0 (Y exactly at its mean) is returned as None.

Time O(1), space O(1).
"""
import math


def predict(mx: float, sx: float, my: float, sy: float, rho: float, x: float) -> float:
    return my + rho * sy / sx * (x - mx)


def expected_z(rho: float, z: float) -> float:
    return rho * z


def prob_y_above_mean(rho: float, z: float) -> float:
    m = rho * z
    if abs(rho) >= 1.0:
        if m == 0:
            return None
        return 1.0 if m > 0 else 0.0
    t = m / math.sqrt(1.0 - rho * rho)
    return 0.5 * math.erfc(-t / math.sqrt(2.0))
