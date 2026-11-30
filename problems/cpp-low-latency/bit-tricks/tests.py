"""Tests for the bit tricks.

Every expected value is pinned from model_* below: plain Python integers, which never overflow, with each answer
computed the slow and obvious way (loops over the 64 bit positions, or exact arithmetic). They share nothing with
the bit tricks in solution.cpp, so validation checks the C++ reference against an independent implementation.
"""
import random

from engine.spec import fn

TOP = 1 << 64           # 2^64: one past the largest std::uint64_t


def U(x):
    """A 64-bit unsigned value as the test format carries it: an integer below 2^63, a decimal string above."""
    assert 0 <= x < TOP
    return x if x < (1 << 63) else str(x)


def model_is_pow2(x):
    return any(x == 1 << k for k in range(64))


def model_popcount(x):
    return sum((x >> k) & 1 for k in range(64))


def model_lowest_set_bit(x):
    return next((k for k in range(64) if (x >> k) & 1), None)


def model_next_pow2(x):
    p = next((1 << k for k in range(64) if (1 << k) >= x), None)
    return p


def model_align_up(x, a):
    if not model_is_pow2(a):
        return None
    m = -(-x // a) * a          # exact ceiling to a multiple of a
    return m if m < TOP else None


def model_next_set(words, start):
    for i in range(start, 64 * len(words)):
        if (words[i // 64] >> (i % 64)) & 1:
            return i
    return None


MODELS = {"is_pow2": model_is_pow2, "popcount": model_popcount, "lowest_set_bit": model_lowest_set_bit,
          "next_pow2": model_next_pow2, "align_up": model_align_up}


def case(name, call, *args, **kw):
    """A test of a scalar function; `args` are Python ints, the expected value comes from the model."""
    return fn(name, call, *[U(x) for x in args], expected=MODELS[call](*args), **kw)


def random_u64(rng):
    """Mostly values of every bit length (so that each part of the word is exercised), sometimes near the top."""
    r = rng.random()
    if r < 0.15:
        return TOP - 1 - rng.randrange(1000)
    if r < 0.3:
        return (1 << rng.randrange(64)) + rng.choice([-1, 0, 1])
    return rng.getrandbits(rng.randint(1, 64))


def tests():
    rng = random.Random(7)
    t = [
        fn("is_pow2(64)", "is_pow2", 64, expected=True),
        fn("is_pow2(96)", "is_pow2", 96, expected=False),
        fn("is_pow2(0) is false", "is_pow2", 0, expected=False),
        fn("popcount(255)", "popcount", 255, expected=8),
        fn("lowest_set_bit(40)", "lowest_set_bit", 40, expected=3),
        fn("lowest_set_bit(0) is nullopt", "lowest_set_bit", 0, expected=None),
        fn("next_pow2(1000)", "next_pow2", 1000, expected=1024),
        fn("next_pow2(1024) is itself", "next_pow2", 1024, expected=1024),
        fn("next_pow2(0) is 1", "next_pow2", 0, expected=1),
        fn("align_up(100, 64)", "align_up", 100, 64, expected=128),
        fn("align_up(100, 48): not a power of two", "align_up", 100, 48, expected=None),
        fn("next_pow2(2^63 + 1) does not fit", "next_pow2", U((1 << 63) + 1), expected=None),
        # edge cases, each pinned by the model
        case("is_pow2(2^63)", "is_pow2", 1 << 63),
        case("popcount(2^64 - 1)", "popcount", TOP - 1),
        case("lowest_set_bit(2^63)", "lowest_set_bit", 1 << 63),
        case("next_pow2(2^63) is 2^63", "next_pow2", 1 << 63),
        case("next_pow2(2^64 - 1) does not fit", "next_pow2", TOP - 1, hidden=True),
        case("align_up(0, 64) is 0", "align_up", 0, 64),
        case("align_up(x, 0): 0 is not a power of two", "align_up", 12345, 0, hidden=True),
        case("align_up(2^64 - 1, 2) would be 2^64", "align_up", TOP - 1, 2),
        case("align_up(2^64 - 64, 64) is aligned already", "align_up", TOP - 64, 64, hidden=True),
        case("align_up(2^63 + 1, 2^63) would be 2^64", "align_up", (1 << 63) + 1, 1 << 63, hidden=True),
    ]
    for call in ("is_pow2", "popcount", "lowest_set_bit", "next_pow2"):
        t.append(case(f"Random 64-bit value: {call}", call, random_u64(rng), hidden=True))
    for k in range(3):
        t.append(case(f"Random align_up #{k + 1}", "align_up", random_u64(rng), 1 << rng.randrange(64), hidden=True))

    # follow-up: next_set on a bitmap
    w = [0b1001, 0, 1 << 63]
    for start, want in [(0, 0), (1, 3), (4, 191), (192, None)]:
        assert model_next_set(w, start) == want
        t.append(fn(f"Follow-up: next_set(w, {start})", "next_set", [U(x) for x in w], start, expected=want,
                    tag="Follow-up"))
    t.append(fn("Follow-up: empty bitmap", "next_set", [], 0, expected=None, tag="Follow-up"))
    t.append(fn("Follow-up: the last bit of the last word", "next_set", [0, 0, U(1 << 63)], 191, expected=191,
                tag="Follow-up"))
    for n, density in [(3, 0.3), (2000, 0.01), (100000, 0.0005)]:
        words = [sum(1 << b for b in range(64) if rng.random() < density) if rng.random() < 0.2 else 0
                 for _ in range(n)]
        start = rng.randrange(64 * n + 70)
        t.append(fn(f"Follow-up: random bitmap of {n} words", "next_set", [U(x) for x in words], start,
                    expected=model_next_set(words, start), tag="Follow-up", hidden=True))
    return t
