"""Kelly sizing: maximise the expected log of the one-round wealth multiplier.

Two outcomes (+gain w.p. p, -loss w.p. q = 1 - p):  g(f) = p log(1 + f gain) + q log(1 - f loss).
    g'(f) = p gain / (1 + f gain) - q loss / (1 - f loss) = 0
    =>  f* = (p gain - q loss) / (gain loss) = p / loss - q / gain.
The binary bet is gain = b, loss = 1:  f* = p - q / b.  A negative value means "do not bet": floor at 0.

Continuous: d log W = (f mu - f^2 sigma^2 / 2) dt + f sigma dB  (Ito), a parabola in f with maximum at mu / sigma^2.

Empirical: g(f) = mean of log(1 + f r_i) is strictly concave with g'(0) = mean(r) and g'(f) -> -inf as
f -> 1 / |min r|, so when mean(r) > 0 and some r < 0 the derivative
    g'(f) = mean of r_i / (1 + f r_i)
has exactly one root in (0, 1 / |min r|). Bisection on g' finds it.

Time O(1) for the closed forms; O(n * 60) for empirical_kelly. Space O(1).
"""
import math


def kelly_binary(p, b):
    return max(0.0, p - (1.0 - p) / b)


def kelly_two_outcome(p, gain, loss):
    return max(0.0, p / loss - (1.0 - p) / gain)


def kelly_continuous(mu, sigma):
    return mu / (sigma * sigma)


def empirical_kelly(returns):
    if math.fsum(returns) <= 0:
        return 0.0
    worst = min(returns)
    if worst >= 0:
        return None
    lo, hi = 0.0, -1.0 / worst              # g' > 0 at lo, g' -> -inf at hi
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mid <= lo or mid >= hi:          # the interval has shrunk to adjacent floats
            break
        if 1.0 + mid * worst <= 0.0:        # numerically at the wipe-out point: the slope is -inf
            hi = mid
            continue
        slope = math.fsum(r / (1.0 + mid * r) for r in returns)
        if slope > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)
