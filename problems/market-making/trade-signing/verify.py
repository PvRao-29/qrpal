"""Independent oracle for trade-signing: two passes over the tape. Pass 1 attaches to every trade its prevailing quote
(if any) and the previous trade's price; pass 2 applies the statement's rules in order (quote rule, then the tick
rule, then "B" with nothing to compare), comparing 2 x price with bid + ask exactly (inputs read as the decimals they
are written as). Volumes are exact sums."""
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _signed(events):
    rows, quote, last_price = [], None, None
    for e in events:
        if e[0] == "Q":
            quote = (_q(e[1]), _q(e[2]))
        else:
            size = _q(e[2]) if len(e) > 2 else F(1)
            rows.append((_q(e[1]), quote, last_price, size))
            last_price = _q(e[1])
    labels = []
    for price, quote, prev_price, _ in rows:
        label = None
        if quote is not None and 2 * price != quote[0] + quote[1]:
            label = "B" if 2 * price > quote[0] + quote[1] else "S"
        elif prev_price is not None:
            if price != prev_price:
                label = "B" if price > prev_price else "S"
            else:
                label = labels[-1]
        else:
            label = "B"
        labels.append(label)
    return labels, [r[3] for r in rows]


def classify(events):
    return _signed(events)[0]


def signed_volume(events):
    labels, sizes = _signed(events)
    v = sum((s if l == "B" else -s for l, s in zip(labels, sizes)), F(0))
    return int(v) if v.denominator == 1 else float(v)


def flow_imbalance(events):
    labels, sizes = _signed(events)
    total = sum(sizes, F(0))
    if total == 0:
        return None
    return float(sum((s if l == "B" else -s for l, s in zip(labels, sizes)), F(0)) / total)
