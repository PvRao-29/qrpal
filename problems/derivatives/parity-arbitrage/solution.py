"""Put-call parity.

A long call and a short put with the same K and T pay max(S_T - K, 0) - max(K - S_T, 0) = S_T - K: a forward.
The same payoff comes from e^{-qT} shares (dividends reinvested grow them to one share) and a short position in K
zero-coupon bonds, so by no-arbitrage
    C - P = S e^{-qT} - K e^{-rT} = e^{-rT} (F - K),   F = S e^{(r - q) T}.
The gap is the left side minus the right side. If the gap is positive the call is rich: sell the call, buy the put,
buy e^{-qT} shares, borrow K e^{-rT} (short K bonds). The payoff at T is -(S_T - K) + S_T - K = 0 and the cash today
is the gap. With quotes, selling uses the bid and buying the ask, so the two directions collect
    sell call / buy put:   C_bid - P_ask - (S e^{-qT} - K e^{-rT})
    buy call / sell put:   P_bid - C_ask + (S e^{-qT} - K e^{-rT})
Their sum is -(spread_C + spread_P) <= 0, so at most one is positive.

Time and space O(1).
"""
import math


def parity_gap(S, K, T, r, q, call, put):
    return call - put - (S * math.exp(-q * T) - K * math.exp(-r * T))


def implied_forward(K, T, r, call, put):
    return K + math.exp(r * T) * (call - put)


def parity_trade(S, K, T, r, q, call_bid, call_ask, put_bid, put_ask):
    shares = math.exp(-q * T)
    fwd = S * shares - K * math.exp(-r * T)          # value today of the forward built from stock and bonds
    sell_call = call_bid - put_ask - fwd
    buy_call = put_bid - call_ask + fwd
    if sell_call > 0:
        return [-1, 1, shares, -float(K), sell_call]
    if buy_call > 0:
        return [1, -1, -shares, float(K), buy_call]
    return None
