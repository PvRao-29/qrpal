"""Signing trades from a merged quote-and-trade tape: a simplified variant of the Lee-Ready procedure.

It differs from Lee and Ready (1991) in two ways, both fixed by the statement: trades are compared with the quote
prevailing now (they lagged quotes by five seconds), and a zero tick copies the previous trade's *label* (as in
Max Dama's code) where the classical tick test uses the direction of the last *non-zero* price change. The two
disagree when the quote moves between trades at the same price; see notes.md.

One pass with three pieces of state: twice the prevailing mid (bid + ask, kept as a sum so that the comparison
with 2 * price stays in integers), the previous trade's price, and the previous trade's label.

For each trade:
    quote rule   2 * price > bid + ask -> "B";  2 * price < bid + ask -> "S"
    tick rule    (trade exactly at the mid, or no quote yet) compare with the previous trade's price:
                 higher -> "B", lower -> "S", equal -> the previous trade's label
    no previous trade -> "B"
Every trade, however it was signed, becomes the "previous trade" for the next one.

Signed volume adds +size for a "B" and -size for an "S"; the imbalance divides it by the total size.

Time O(n), space O(1) beyond the output.
"""


def _labels(events):
    """Yields (label, event) for every trade on the tape."""
    twice_mid = None
    last_price = None
    last_label = "B"                      # used only by the very first trade when the quote rule cannot decide
    for e in events:
        if e[0] == "Q":
            twice_mid = e[1] + e[2]
            continue
        price = e[1]
        if twice_mid is not None and 2 * price != twice_mid:
            label = "B" if 2 * price > twice_mid else "S"
        elif last_price is None or price == last_price:
            label = last_label
        else:
            label = "B" if price > last_price else "S"
        last_price, last_label = price, label
        yield label, e


def classify(events):
    return [label for label, _ in _labels(events)]


def signed_volume(events):
    return sum(e[2] if label == "B" else -e[2] for label, e in _labels(events))


def flow_imbalance(events):
    signed = total = 0
    for label, e in _labels(events):
        signed += e[2] if label == "B" else -e[2]
        total += e[2]
    return signed / total if total else None
