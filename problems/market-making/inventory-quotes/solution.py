"""Quoting with inventory: the Avellaneda-Stoikov approximation, and where its spread term comes from.

Reservation price: a maker with exponential utility (risk aversion gamma) who holds q units until the horizon,
with the value normal around the mid with variance sigma^2 * time_left, is indifferent to trading one more unit
at mid - (2q + 1) gamma sigma^2 t / 2 (buying) and mid - (2q - 1) gamma sigma^2 t / 2 (selling). Their average is

    r = mid - q gamma sigma^2 t,

and they are gamma sigma^2 t apart. With fill intensity A exp(-k * distance) the maker posts each quote
(1 / gamma) ln(1 + gamma / k) beyond the matching indifference price, so

    spread = gamma sigma^2 t + (2 / gamma) ln(1 + gamma / k),      bid, ask = r -/+ spread / 2.

As gamma -> 0 the log term tends to 2 / k. log1p keeps it accurate when gamma / k is tiny; gamma == 0 is the limit.

Risk-neutral distance: maximise (profit per fill) * (fill rate).
    exponential   d/dx [x exp(-k x)] = (1 - k x) exp(-k x) = 0                      ->  x = 1 / k
    power law     d/dx [x (1 + x/d0)^-beta] = 0  <=>  1 + x/d0 = beta x / d0          ->  x = d0 / (beta - 1)

Time O(1), space O(1).
"""
import math


def skew_to_flatten(q, gamma, sigma, time_left):
    return -q * gamma * sigma * sigma * time_left


def reservation_price(mid, q, gamma, sigma, time_left):
    return mid + skew_to_flatten(q, gamma, sigma, time_left)


def optimal_spread(gamma, sigma, time_left, k):
    if gamma == 0:
        return 2 / k
    return gamma * sigma * sigma * time_left + 2 * math.log1p(gamma / k) / gamma


def quotes(mid, q, gamma, sigma, time_left, k):
    r = reservation_price(mid, q, gamma, sigma, time_left)
    half = optimal_spread(gamma, sigma, time_left, k) / 2
    return [r - half, r + half]


def best_distance_exponential(k):
    return 1 / k


def best_distance_power(delta0, beta):
    return delta0 / (beta - 1)
