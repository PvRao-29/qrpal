"""Side information in a horse race is worth its mutual information.

Without the signal the best fully invested bets are b(x) = p(x) and W* = sum_x p(x) log2(p(x) o_x). Seeing Y = y
first, the same argument applied to p(x | y) gives b(x | y) = p(x | y), and averaging over y,
    W*_{X|Y} = sum_{x,y} p(x, y) log2(p(x | y) o_x).
The difference is sum_{x,y} p(x, y) log2(p(x | y) / p(x)) = I(X; Y): the odds cancel.

Follow-up: betting your belief q(x | y) instead gives W = W*_{X|Y} - sum_y p(y) D(p(.|y) || q(.|y)), so the gain over
the no-signal optimum is I(X;Y) - E_y D(p(.|y) || q(.|y)); minus infinity (None) if q puts 0 on a horse that can
win given y.

All in bits, 0 log 0 = 0; the joint weights are normalised by their total. Time O(|X| |Y|); space O(|X| + |Y|).
"""
import math

LN2 = math.log(2)


def _normalise(joint):
    tot = math.fsum(math.fsum(r) for r in joint)
    P = [[v / tot for v in r] for r in joint]
    px = [math.fsum(r) for r in P]
    py = [math.fsum(P[x][y] for x in range(len(P))) for y in range(len(P[0]))]
    return P, px, py


def mutual_information_bits(joint):
    P, px, py = _normalise(joint)
    terms = [P[x][y] * math.log(P[x][y] / (px[x] * py[y]))
             for x in range(len(P)) for y in range(len(py)) if P[x][y] > 0]
    return math.fsum(terms) / LN2


def side_info_gain(joint, odds):
    return mutual_information_bits(joint)


def misinformed_gain(joint, odds, belief):
    P, px, py = _normalise(joint)
    loss = []
    for y in range(len(py)):
        if py[y] == 0:
            continue
        for x in range(len(px)):
            if P[x][y] == 0:
                continue
            q = belief[y][x]
            if q <= 0:
                return None
            loss.append(P[x][y] * math.log(P[x][y] / py[y] / q))
    return mutual_information_bits(joint) - math.fsum(loss) / LN2
