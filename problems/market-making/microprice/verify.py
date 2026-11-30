"""Independent oracle for microprice, exact (inputs read as the decimals they are written as).

The weighted mid as an expected next price: the book ticks up with probability bid_size / (bid_size + ask_size), so
fair = bid + (ask - bid) x that probability. mid_from_imbalance maps the imbalance I back to the sizes (1 + I, 1 - I)
and applies the same rule.
"""
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def weighted_mid(bid, bid_size, ask, ask_size):
    b, bs, a, as_ = _q(bid), _q(bid_size), _q(ask), _q(ask_size)
    if bs + as_ == 0:
        return None
    return float(b + (a - b) * bs / (bs + as_))


def imbalance(bid_size, ask_size):
    bs, as_ = _q(bid_size), _q(ask_size)
    if bs + as_ == 0:
        return None
    return float((bs - as_) / (bs + as_))


def mid_from_imbalance(bid, ask, imb):
    i = _q(imb)
    return weighted_mid(bid, 1 + i, ask, 1 - i)
