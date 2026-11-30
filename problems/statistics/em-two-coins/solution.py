"""EM for a mixture of two coins.

Model: session i picks coin A with probability w (1/2 in Part 1) and coin B otherwise, flips it n_i times and
records h_i heads. Which coin was used is hidden.

E-step. By Bayes, the probability that session i used coin A given the current parameters is
    r_i = w L_A / (w L_A + (1 - w) L_B),   L_c = theta_c^h_i (1 - theta_c)^(n_i - h_i)
(the binomial coefficient is the same for both coins and cancels). With many flips L_c underflows, so work
with log L_c and write r_i = 1 / (1 + exp(log_b - log_a)), a logistic function of the log-odds.

M-step. Treat r_i as a fractional label. The weighted likelihood is maximised by
    theta_A = sum r_i h_i / sum r_i n_i,   theta_B = sum (1 - r_i) h_i / sum (1 - r_i) n_i,
and, when the mixing weight is also estimated, w = mean of r_i.

The observed-data log-likelihood  sum_i log( w Bin(h_i; n_i, theta_A) + (1 - w) Bin(h_i; n_i, theta_B) )
never decreases from one iteration to the next. It is evaluated with log-sum-exp.

Time O(iterations * sessions), space O(sessions).
"""
import math


def _log_lik_terms(h, n, theta):
    """log of theta^h (1 - theta)^(n - h), with 0 * log(0) = 0."""
    out = 0.0
    if h:
        out += h * math.log(theta)
    if n - h:
        out += (n - h) * math.log(1.0 - theta)
    return out


def _responsibility(h, n, theta_a, theta_b, weight_a):
    """P(coin A | h heads in n flips), computed from the log-odds so nothing underflows."""
    d = (math.log(1.0 - weight_a) + _log_lik_terms(h, n, theta_b)) - (math.log(weight_a) + _log_lik_terms(h, n, theta_a))
    if d > 0:                              # coin B is more likely: avoid exp of a large positive number
        e = math.exp(-d)
        return e / (1.0 + e)
    return 1.0 / (1.0 + math.exp(d))


def _em(heads, flips, theta_a, theta_b, weight_a, iterations, fit_weight):
    for _ in range(iterations):
        r = [_responsibility(h, n, theta_a, theta_b, weight_a) for h, n in zip(heads, flips)]
        heads_a = sum(ri * h for ri, h in zip(r, heads))
        flips_a = sum(ri * n for ri, n in zip(r, flips))
        heads_b = sum((1.0 - ri) * h for ri, h in zip(r, heads))
        flips_b = sum((1.0 - ri) * n for ri, n in zip(r, flips))
        theta_a, theta_b = heads_a / flips_a, heads_b / flips_b
        if fit_weight:
            weight_a = sum(r) / len(r)
    return theta_a, theta_b, weight_a


def em_two_coins(heads, flips, theta_a, theta_b, iterations):
    a, b, _ = _em(heads, flips, theta_a, theta_b, 0.5, iterations, False)
    return [a, b]


def em_log_likelihood(heads, flips, theta_a, theta_b):
    total = 0.0
    for h, n in zip(heads, flips):
        la = _log_lik_terms(h, n, theta_a)
        lb = _log_lik_terms(h, n, theta_b)
        hi, lo = max(la, lb), min(la, lb)
        total += math.log(math.comb(n, h)) + hi + math.log(0.5 * (1.0 + math.exp(lo - hi)))
    return total


def em_two_coins_weighted(heads, flips, theta_a, theta_b, weight_a, iterations):
    a, b, w = _em(heads, flips, theta_a, theta_b, weight_a, iterations, True)
    return [a, b, w]
