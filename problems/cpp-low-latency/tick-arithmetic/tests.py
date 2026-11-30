"""Tests for prices as integer ticks.

Every expected value is pinned from the model_* functions below, which use fractions.Fraction: Python reads a
decimal string such as "101.25" as the exact rational 10125/100, and its integers never overflow. That shares
nothing with the nano-unit parsing and the __int128 range checks in solution.cpp, so validation checks the C++
reference against an independent implementation.
"""
import math
import random
from fractions import Fraction

from engine.spec import fn

LO, HI = -(1 << 63), (1 << 63) - 1     # the long long range


def model_to_ticks(price, tick_size):
    q = Fraction(price) / Fraction(tick_size)
    return q.numerator if q.denominator == 1 else None


def model_notional_nanos(price_ticks, qty, tick_size):
    v = Fraction(price_ticks) * Fraction(tick_size) * qty * 10**9
    assert v.denominator == 1           # a tick size has at most 9 decimals, so this is a whole number of nanos
    v = int(v)
    return v if LO <= v <= HI else None


def model_fee_cents(notional_nanos, bps):
    cents = Fraction(abs(notional_nanos), 10**9) * Fraction(bps, 10_000) * 100
    return math.ceil(cents)


def ticks(name, price, tick_size, want=..., **kw):
    expected = model_to_ticks(price, tick_size)
    assert want is ... or want == expected, f"{name}: hand answer {want} != model {expected}"
    return fn(name, "to_ticks", price, tick_size, expected=expected, **kw)


def notional(name, price_ticks, qty, tick_size, want=..., **kw):
    expected = model_notional_nanos(price_ticks, qty, tick_size)
    assert want is ... or want == expected, f"{name}: hand answer {want} != model {expected}"
    return fn(name, "notional_nanos", price_ticks, qty, tick_size, expected=expected, tag="Follow-up", **kw)


def fee(name, notional_nanos, bps, want=..., **kw):
    expected = model_fee_cents(notional_nanos, bps)
    assert want is ... or want == expected, f"{name}: hand answer {want} != model {expected}"
    return fn(name, "fee_cents", notional_nanos, bps, expected=expected, tag="Follow-up", **kw)


TICKS = ["0.01", "0.05", "0.25", "0.5", "1", "5", "0.0001", "0.00005", "0.000000001", "2.5", "0.125"]


def decimal_text(value, rng):
    """An exact decimal string for a Fraction whose denominator divides 10^9, sometimes with extra zeros."""
    nanos = value * 10**9
    assert nanos.denominator == 1
    nanos = int(nanos)
    sign = "-" if nanos < 0 else ""
    whole, frac = divmod(abs(nanos), 10**9)
    frac = f"{frac:09d}".rstrip("0")
    if frac and rng.random() < 0.3:
        frac += "0" * rng.randint(0, 9 - len(frac))
    text = sign + str(whole) + ("." + frac if frac else ("." + "0" * rng.randint(1, 3) if rng.random() < 0.2 else ""))
    assert Fraction(text) == value and len(str(whole)) <= 9 and len(text.split(".")[-1]) <= 9
    return text


def random_price(rng, tick_size, on_grid):
    """A price string on the tick grid, or (on_grid=False) a price a random number of nanos off it."""
    tick_nanos = int(Fraction(tick_size) * 10**9)
    assert on_grid or tick_nanos > 1, "every price is on a one-nano grid"
    k = rng.randint(-10**6, 10**8) if rng.random() < 0.8 else rng.randint(-10**12, 10**12)
    nanos = k * tick_nanos + (0 if on_grid else rng.randrange(1, tick_nanos))
    while abs(nanos) >= 10**18:
        nanos //= 7
    return decimal_text(Fraction(nanos, 10**9), rng)


def tests():
    rng = random.Random(3)
    t = [
        ticks("101.25 on a 0.05 grid", "101.25", "0.05", 2025),
        ticks("101.27 is off the 0.05 grid", "101.27", "0.05", None),
        ticks("1.15 / 0.05 (a double says 22.999...)", "1.15", "0.05", 23),
        ticks("0.3 / 0.1 (a double says 2.999...)", "0.3", "0.1", 3),
        ticks("A whole price", "100", "0.25", 400),
        ticks("A negative price", "-3.5", "0.5", -7),
        ticks("Trailing zeros", "1.10", "0.1", 11),
        ticks("A tick larger than 1", "125", "5", 25),
        ticks("Off a tick larger than 1", "123", "5", None),
        ticks("Zero and minus zero", "-0.00", "0.01", 0),
        ticks("The largest count", "999999999.999999999", "0.000000001", 999999999999999999),
        ticks("One nano is not a cent", "0.000000001", "0.01", None, hidden=True),
        ticks("Leading zeros and a fractional tick", "007.5", "2.5", 3, hidden=True),
        ticks("Ticks of 0.00005", "1.23455", "0.00005", 24691, hidden=True),
    ]
    for k in range(6):
        on_grid = k % 2 == 0
        tick = rng.choice(TICKS if on_grid else TICKS[:-3] + TICKS[-2:])
        price = random_price(rng, tick, on_grid)
        assert (model_to_ticks(price, tick) is not None) == on_grid
        t.append(ticks(f"Random price on a {tick} grid #{k + 1}", price, tick, hidden=True))

    t += [
        notional("Notional: 101.25 x 300", 2025, 300, "0.05", 30375 * 10**9),
        notional("Notional: a negative price", -7, 2, "0.5", -7 * 10**9),
        notional("Notional: zero quantity", HI, 0, "0.01", 0),
        notional("Notional: one nano", 1, 1, "0.000000001", 1),
        notional("Notional: far too large", 500000, 20000000, "1", None),
        notional("Notional: exactly the largest long long", HI, 1, "0.000000001", HI),
        notional("Notional: one past the largest", HI, 1, "0.000000002", None, hidden=True),
        notional("Notional: exactly the smallest long long", LO, 1, "0.000000001", LO, hidden=True),
        notional("Notional: price x qty already overflows 64 bits", 10**12, 10**12, "0.01", None, hidden=True),
        fee("Fee: 2 bps on 30,375", 30375 * 10**9, 2, 608),
        fee("Fee: a hundredth of a cent rounds up", 10**9, 1, 1),
        fee("Fee: an exact cent", 100 * 10**9, 1, 1),
        fee("Fee: on a negative notional", -30375 * 10**9, 2, 608),
        fee("Fee: zero bps", 30375 * 10**9, 0, 0),
        fee("Fee: the product passes 2^63", HI, 10_000, 922337203686, hidden=True),
        fee("Fee: -2^63 has no positive long long", LO, 10_000, 922337203686, hidden=True),
    ]
    for k in range(4):
        tick = rng.choice(TICKS)
        price = Fraction(rng.randint(-10**3, 10**5)) + Fraction(rng.randint(0, 10**4), 10**4)
        pt, qty = int(price / Fraction(tick)), rng.randint(0, 2 * 10**4)      # a realistic order: in range
        t.append(notional(f"Notional: random #{k + 1}", pt, qty, tick, hidden=True))
        n = model_notional_nanos(pt, qty, tick)
        t.append(fee(f"Fee: random #{k + 1}", n if n is not None else rng.randint(LO, HI), rng.randint(0, 50),
                     hidden=True))
    return t
