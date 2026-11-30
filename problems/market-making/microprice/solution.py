"""Microprice (size-weighted midpoint).

The side with less size is the one likely to be exhausted first, so the next mid move is towards it. Weight each
price by the size resting on the OTHER side:

    micro = (bid * ask_size + ask * bid_size) / (bid_size + ask_size)

With imbalance I = (bid_size - ask_size) / (bid_size + ask_size) in [-1, 1], the weight on the ask is
bid_size / total = (1 + I) / 2, so

    micro = bid + (ask - bid) * (1 + I) / 2 = mid + I * (ask - bid) / 2.

Time O(1), space O(1).
"""


def weighted_mid(bid, bid_size, ask, ask_size):
    total = bid_size + ask_size
    if total == 0:
        return None
    return (bid * ask_size + ask * bid_size) / total


def imbalance(bid_size, ask_size):
    total = bid_size + ask_size
    if total == 0:
        return None
    return (bid_size - ask_size) / total


def mid_from_imbalance(bid, ask, imb):
    return (bid + ask) / 2 + imb * (ask - bid) / 2
