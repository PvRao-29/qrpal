"""Independent oracle for adverse-selection: enumerate the joint table (value x trader type x direction) with exact
probabilities (inputs read as the decimals they are written as) and condition by summing over it; the belief after a
tape applies Bayes once to the likelihood of the whole sequence (a product over trades of a sum over trader types),
not trade by trade."""
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _p_dir(value_high, informed, direction):
    """P(order direction | value): informed traders follow the value, noise traders flip a coin."""
    i = _q(informed)
    knows = 1 if (direction == "B") == value_high else 0
    return i * knows + (1 - i) * F(1, 2)


def quotes(v_low, v_high, p_high, informed):
    vl, vh, ph = _q(v_low), _q(v_high), _q(p_high)
    out = []
    for d in ("S", "B"):
        joint = [(vh, ph * _p_dir(True, informed, d)), (vl, (1 - ph) * _p_dir(False, informed, d))]
        out.append(float(sum(v * w for v, w in joint) / sum(w for _, w in joint)))
    return out


def belief_after(p_high, informed, trades):
    ph = _q(p_high)
    like_h, like_l = F(1), F(1)
    for d in trades:
        like_h *= _p_dir(True, informed, d)
        like_l *= _p_dir(False, informed, d)
    return float(ph * like_h / (ph * like_h + (1 - ph) * like_l))
