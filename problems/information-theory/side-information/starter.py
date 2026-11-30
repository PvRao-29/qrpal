def mutual_information_bits(joint: list) -> float:
    """I(X;Y) in bits; joint[x][y] are nonnegative weights proportional to P(X = x, Y = y)."""
    pass


def side_info_gain(joint: list, odds: list) -> float:
    """Growth-optimal doubling rate (bits) when Y is seen before betting, minus the optimum without Y."""
    pass


def misinformed_gain(joint: list, odds: list, belief: list) -> float:
    """Follow-up: doubling rate when betting belief[y] after seeing y, minus the no-signal optimum; None if -inf."""
    pass
