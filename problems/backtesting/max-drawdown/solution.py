"""Maximum drawdown, longest time under water, and drawdown of cumulative PnL.

For a fixed trough time t, the worst peak to measure from is the highest equity at or before t. So one pass that
carries the running peak H is enough:

    E <- E * (1 + r);   H <- max(H, E);   answer <- max(answer, 1 - E / H)

Time under water uses the same pass: a counter that grows while E < H and resets when E >= H. The PnL version
replaces the product by a sum and the ratio by a difference.

Time O(n), space O(1).
"""


def max_drawdown(returns):
    equity = peak = 1.0
    worst = 0.0
    for r in returns:
        equity *= 1.0 + r
        if equity > peak:
            peak = equity
        else:
            worst = max(worst, 1.0 - equity / peak)
    return worst


def longest_underwater(returns):
    equity = peak = 1.0
    run = best = 0
    for r in returns:
        equity *= 1.0 + r
        if equity < peak:
            run += 1
            best = max(best, run)
        else:
            peak = equity
            run = 0
    return best


def drawdown_pnl(pnl):
    total = peak = 0.0
    worst = 0.0
    for x in pnl:
        total += x
        if total > peak:
            peak = total
        else:
            worst = max(worst, peak - total)
    return worst
