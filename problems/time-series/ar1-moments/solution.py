"""AR(1) moments.

Y_t = c + phi * Y_{t-1} + eps_t, with eps i.i.d., mean 0, standard deviation sigma, independent of the past.

Stationary case (|phi| < 1): the mean, variance and autocovariances do not depend on t, so take the mean and the
variance of both sides and solve.

    mu = c + phi * mu                 =>  mu = c / (1 - phi)
    v  = phi^2 * v + sigma^2          =>  v  = sigma^2 / (1 - phi^2)
    Cov(Y_{t+h}, Y_t) = phi * Cov(Y_{t+h-1}, Y_t) = ... = phi^h * v      =>  rho(h) = phi^h

Deviations from the mean shrink by a factor phi per step, so they halve after ln(1/2) / ln(phi) steps
(only meaningful for 0 < phi < 1).

Forecast: apply the recursion h times with every future shock replaced by its mean, 0.

    E[Y_{t+h} | Y_t = y] = phi^h * y + c * (1 + phi + ... + phi^(h-1))

The geometric sum is (1 - phi^h) / (1 - phi), and simply h when phi = 1. No stationarity needed.

Time O(1) (one power), space O(1).
"""
import math


def ar1_mean(c, phi):
    if abs(phi) >= 1:
        return None
    return c / (1 - phi)


def ar1_variance(phi, sigma):
    if abs(phi) >= 1:
        return None
    return sigma * sigma / (1 - phi * phi)


def ar1_autocorr(phi, h):
    if abs(phi) >= 1:
        return None
    return float(phi) ** h


def half_life(phi):
    if not 0 < phi < 1:
        return None
    return math.log(0.5) / math.log(phi)


def forecast(c, phi, y_now, h):
    if phi == 1:
        return y_now + c * h
    decay = float(phi) ** h
    return decay * y_now + c * (1 - decay) / (1 - phi)
