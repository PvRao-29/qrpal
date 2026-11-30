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

Numerics. Both coins' responsibilities are kept as logarithms and each coin's weights are rescaled by their own
largest value before the M-step. Computing 1 - r_i in linear space fails when one coin explains every session
far better (thousands of flips): r_i rounds to 1, every weight of the other coin becomes 0, and its update is 0/0.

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


def _logaddexp(x, y):
    hi, lo = max(x, y), min(x, y)
    return hi + math.log1p(math.exp(lo - hi))


def _logsumexp(xs):
    m = max(xs)
    return m + math.log(sum(math.exp(x - m) for x in xs))


def _weighted_ratio(log_w, heads, flips):
    """sum w_i h_i / sum w_i n_i for weights given by their logs. The weights are rescaled by their largest one
    first: when every session is far more likely under the other coin, all of them underflow to zero in linear
    space, yet their ratios (which are all the estimate depends on) are perfectly well defined."""
    m = max(log_w)
    w = [math.exp(x - m) for x in log_w]
    return sum(wi * h for wi, h in zip(w, heads)) / sum(wi * n for wi, n in zip(w, flips))


def _em(heads, flips, theta_a, theta_b, weight_a, iterations, fit_weight):
    log_wa = math.log(weight_a)
    log_wb = math.log1p(-weight_a)
    for _ in range(iterations):
        # E-step in log space: log r_i (coin A) and log(1 - r_i) (coin B), each normalised on its own. Taking
        # 1 - r_i in linear space would lose coin B's weights entirely once r_i rounds to 1.
        la = [log_wa + _log_lik_terms(h, n, theta_a) for h, n in zip(heads, flips)]
        lb = [log_wb + _log_lik_terms(h, n, theta_b) for h, n in zip(heads, flips)]
        z = [_logaddexp(x, y) for x, y in zip(la, lb)]
        log_ra = [x - zi for x, zi in zip(la, z)]
        log_rb = [y - zi for y, zi in zip(lb, z)]
        theta_a, theta_b = _weighted_ratio(log_ra, heads, flips), _weighted_ratio(log_rb, heads, flips)
        if fit_weight:      # w = mean of r_i, kept as a log so that a vanishing coin does not become log(0)
            log_wa = _logsumexp(log_ra) - math.log(len(heads))
            log_wb = _logsumexp(log_rb) - math.log(len(heads))
    return theta_a, theta_b, math.exp(log_wa)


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
