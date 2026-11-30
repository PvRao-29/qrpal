"""Market maker's ledger.

Every trade moves two numbers. When the customer buys ("B") we sell: position -= qty, cash += price * qty.
When the customer sells ("S") we buy: position += qty, cash -= price * qty. Marking what is left at `value`:

    pnl = cash + position * value

which is linear in value, so it is zero at value = -cash / position (undefined when flat: the P&L is then locked in).
Inventory skew: centre the quote at theo - skew * position, then put half the width on each side.

Time O(len(trades)), space O(1).
"""


def settle(trades, value):
    position = 0
    cash = 0
    for side, price, qty in trades:
        if side == "B":            # customer buys, we sell
            position -= qty
            cash += price * qty
        else:                      # customer sells, we buy
            position += qty
            cash -= price * qty
    return [position, cash, cash + position * value]


def breakeven(trades):
    position, cash, _ = settle(trades, 0)
    if position == 0:
        return None
    return -cash / position


def skewed_quote(theo, width, position, skew):
    centre = theo - skew * position
    return [centre - width / 2, centre + width / 2]
