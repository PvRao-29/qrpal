"""Exit of a drifted Brownian motion X_t = mu t + sigma W_t from the interval (-b, a), started at 0.

Exit side. exp(-theta X_t) with theta = 2 mu / sigma^2 is a martingale (the scale function). Optional
stopping at the exit time T, with P = P(X_T = a):

    1 = P e^(-theta a) + (1 - P) e^(theta b)    =>    P = (1 - e^(-theta b)) / (1 - e^(-theta (a + b)))

(the gambler's-ruin formula with r^k replaced by e^(-theta * distance)), and P = b / (a + b) when mu = 0.

Exit time. X_t - mu t is a martingale, so E[X_T] = mu E[T]:

    E[T] = (a P - b (1 - P)) / mu     (mu != 0),         E[T] = a b / sigma^2     (mu = 0, from X_t^2 - sigma^2 t).

Numerics. 1 - e^(-u) is taken through expm1 so small drifts keep their digits, and for theta < 0 the
formula is mirrored so that every exponent is negative (no overflow). The exit-time quotient is 0/0 as
mu -> 0. Its numerator, over the common denominator D = e^(theta b) - e^(-theta a), is

    a (e^(theta b) - 1) + b (e^(-theta a) - 1) = a b * sum_{k >= 2} theta^k (b^(k-1) - (-a)^(k-1)) / k!

(the k = 1 terms cancel exactly), and this series is summed directly when |theta| (a + b) is small.

Maximum. For driftless sigma W, reflecting the path after it first reaches a shows
P(max_{s <= t} sigma W_s >= a) = 2 P(sigma W_t >= a) = erfc(a / (sigma sqrt(2 t))).

Time O(1), space O(1).
"""
import math


def prob_hit_upper(a: float, b: float, mu: float, sigma: float) -> float:
    theta = 2.0 * mu / (sigma * sigma)
    if theta == 0.0:
        return b / (a + b)
    if theta > 0.0:
        return math.expm1(-theta * b) / math.expm1(-theta * (a + b))
    # theta < 0: P(up) = e^(theta a) (1 - e^(theta b)) / (1 - e^(theta (a + b)))
    return math.exp(theta * a) * math.expm1(theta * b) / math.expm1(theta * (a + b))


def expected_exit_time(a: float, b: float, mu: float, sigma: float) -> float:
    theta = 2.0 * mu / (sigma * sigma)
    if theta == 0.0:
        return a * b / (sigma * sigma)
    if abs(theta) * (a + b) >= 0.1:
        p = prob_hit_upper(a, b, mu, sigma)
        q = prob_hit_upper(b, a, -mu, sigma)             # P(exit at -b), computed directly rather than as 1 - p
        return (a * p - b * q) / mu
    # small drift: E[T] = a b * S / (D * mu) with
    #   S = sum_{k >= 2} theta^k (b^(k-1) - (-a)^(k-1)) / k!     and     D = e^(theta b) - e^(-theta a)
    total, up, down = 0.0, 1.0, 1.0                      # up = (theta b)^(k-1) / k!, down = (-theta a)^(k-1) / k!
    for k in range(2, 40):
        up *= theta * b / k
        down *= -theta * a / k
        total += up - down
        if abs(up) + abs(down) < 1e-18 * abs(total):
            break
    denom = math.expm1(theta * b) - math.expm1(-theta * a)
    return a * b * theta * total / (denom * mu)


def prob_max_exceeds(a: float, t: float, sigma: float) -> float:
    return math.erfc(a / (sigma * math.sqrt(2.0 * t)))
