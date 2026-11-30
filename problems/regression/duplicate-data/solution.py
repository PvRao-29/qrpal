"""Stacking copies of the data.

Stack m copies of (X, y). Every sum over rows is multiplied by m:

    X'X -> m X'X,   X'y -> m X'y      =>  beta = (X'X)^-1 X'y is unchanged
    RSS -> m RSS,   TSS -> m TSS      =>  R^2 = 1 - RSS/TSS is unchanged

The software now believes it has m*n independent rows:

    sigma2_new = m RSS / (m n - p)
    Var_new    = sigma2_new * (m X'X)^-1 = RSS / (m n - p) * (X'X)^-1

while the original was RSS / (n - p) * (X'X)^-1. So

    se_new = se * sqrt((n - p) / (m n - p))     (about se / sqrt(m) for large n),    t_new = beta / se_new.

Adjusted R^2 = 1 - (1 - R^2) (n - 1) / (n - p) does move, because n is replaced by m n.

Time O(1), space O(1).
"""
import math


def after_duplication(beta: float, se: float, n: int, p: int, copies: int) -> list:
    se_new = se * math.sqrt((n - p) / (copies * n - p))
    return [beta, se_new, beta / se_new]


def r2_after_duplication(r2: float, copies: int) -> float:
    return r2


def adjusted_r2(r2: float, n: int, p: int) -> float:
    return 1.0 - (1.0 - r2) * (n - 1) / (n - p)
