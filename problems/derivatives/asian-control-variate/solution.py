"""Discretely monitored Asian calls: the geometric closed form and a control-variate Monte Carlo.

Fixings at t_i = i T/n, i = 1..n. ln S_{t_i} = ln S + nu t_i + sigma W_{t_i}, nu = r - q - sigma^2/2, so
ln G = (1/n) sum ln S_{t_i} is normal with
    mean  mu = ln S + nu T (n + 1)/(2n),
    var   v  = sigma^2/n^2 sum_{i,j} min(t_i, t_j) = sigma^2 T (n + 1)(2n + 1)/(6 n^2),
and the geometric call is e^{-rT} [e^{mu + v/2} N(d1) - K N(d2)], d1 = (mu - ln K + v)/sqrt v, d2 = d1 - sqrt v.
Monte Carlo from given normals: build each path multiplicatively, payoff Y = e^{-rT}(A - K)^+ with the arithmetic
mean A, and the control G = e^{-rT}(Geo - K)^+ whose mean G* is known exactly. With beta = cov(Y, G)/var(G)
(sample moments), the estimator mean(Y) - beta (mean(G) - G*) has variance (1 - corr^2) times the plain one;
standard errors use the sample sd with divisor M - 1, over sqrt(M).

Time O(M n), space O(M).
"""
import math


def _N(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def geometric_asian_call(S, K, T, r, q, sigma, n):
    mu = math.log(S) + (r - q - 0.5 * sigma * sigma) * T * (n + 1) / (2 * n)
    v = sigma * sigma * T * (n + 1) * (2 * n + 1) / (6 * n * n)
    sv = math.sqrt(v)
    d1 = (mu - math.log(K) + v) / sv
    return math.exp(-r * T) * (math.exp(mu + 0.5 * v) * _N(d1) - K * _N(d1 - sv))


def _payoffs(S, K, T, r, q, sigma, normals):
    n = len(normals[0])
    dt = T / n
    drift, vol = (r - q - 0.5 * sigma * sigma) * dt, sigma * math.sqrt(dt)
    disc = math.exp(-r * T)
    Y, G = [], []
    for zs in normals:
        s, tot, logs = S, 0.0, 0.0
        for z in zs:
            s *= math.exp(drift + vol * z)
            tot += s
            logs += math.log(s)
        Y.append(disc * max(tot / n - K, 0.0))
        G.append(disc * max(math.exp(logs / n) - K, 0.0))
    return Y, G


def _mean_se(xs):
    m = len(xs)
    mean = sum(xs) / m
    var = sum((x - mean) ** 2 for x in xs) / (m - 1)
    return [mean, math.sqrt(var / m)]


def asian_mc(S, K, T, r, q, sigma, normals):
    return _mean_se(_payoffs(S, K, T, r, q, sigma, normals)[0])


def asian_cv(S, K, T, r, q, sigma, normals):
    Y, G = _payoffs(S, K, T, r, q, sigma, normals)
    m = len(Y)
    my, mg = sum(Y) / m, sum(G) / m
    sgg = sum((g - mg) ** 2 for g in G)
    beta = sum((y - my) * (g - mg) for y, g in zip(Y, G)) / sgg if sgg > 0 else 0.0
    exact = geometric_asian_call(S, K, T, r, q, sigma, len(normals[0]))
    est = my - beta * (mg - exact)
    resid = [y - beta * g for y, g in zip(Y, G)]
    return [est, _mean_se(resid)[1]]
