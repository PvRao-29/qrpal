"""Making a market on a random total.

One fair die with faces 1..s has mean (s + 1) / 2 and variance (s^2 - 1) / 12. Independent dice add in mean and
in variance, so n dice have mean n (s + 1) / 2 and sd sqrt(n (s^2 - 1) / 12). The quote is mean -/+ z sd.

Random number of terms (N independent of the X's): condition on N.
    E[S] = E[N] E[X]
    Var(S) = E[Var(S | N)] + Var(E[S | N]) = E[N] Var(X) + Var(N) E[X]^2

Cards (no replacement): with M cards left, mean m and population variance v, the n still to come have
    E = n m,    Var = n v (M - n) / (M - 1)
because each pair of draws has covariance -v / (M - 1). The revealed cards add a constant.

Time O(len(deck) * len(known)) for the card removal, O(1) otherwise.
"""
import math


def sum_stats(n, sides):
    mean = n * (sides + 1) / 2
    var = n * (sides * sides - 1) / 12
    return [mean, math.sqrt(var)]


def quote(n, sides, z):
    mean, sd = sum_stats(n, sides)
    return [mean - z * sd, mean + z * sd]


def random_sum_stats(mean_n, var_n, mean_x, var_x):
    return [mean_n * mean_x, mean_n * var_x + var_n * mean_x ** 2]


def fair_value(deck, known, n_unknown):
    rest = list(deck)
    for card in known:
        rest.remove(card)
    base = sum(known)
    m = len(rest)
    if n_unknown == 0:
        return [base, 0.0]
    mu = sum(rest) / m
    var = sum((c - mu) ** 2 for c in rest) / m           # population variance of the unseen cards
    fpc = (m - n_unknown) / (m - 1) if m > 1 else 0.0     # finite-population correction
    return [base + n_unknown * mu, math.sqrt(n_unknown * var * fpc)]
