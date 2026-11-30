"""Bootstrap and delta-method standard errors for a Sharpe ratio, alone and as a difference of two.

SR = mu / sigma with plug-in moments (divide by n), a smooth function of the first two sample moments.

Delta method. Linearise SR-hat around the truth: with m2 the variance,
    SR-hat - SR ~ mean of IF(r_i),   IF(r) = (r - mu)/sigma - SR ((r - mu)^2 - sigma^2) / (2 sigma^2),
the influence function (the gradient of mu / sqrt(m2) applied to the per-observation deviations of the
moments). Var IF = 1 - gamma SR + (kappa - 1) SR^2 / 4, with gamma = m3/m2^1.5 the skewness and kappa = m4/m2^2
the (raw) kurtosis; for normal returns 1 + SR^2 / 2. So se = sqrt((1 - gamma SR + (kappa - 1) SR^2 / 4) / n),
with plug-in moments.

Difference of two Sharpe ratios on the same dates: the influence functions subtract, and
Var(SR1-hat - SR2-hat) ~ (1/n) mean (IF1_i - IF2_i)^2, which contains -2 Cov(IF1, IF2): positively correlated
strategies have a much smaller standard error of the difference.

Bootstrap. SR* on each given resample (for the difference, the same indices for both series, so the dependence
between them is kept), se = sample sd of the B values (divisor B - 1), bias = mean SR* - SR-hat.

Numerics: every moment is computed from deviations about the mean (two passes, math.fsum), so a common level
that is large against the spread costs nothing. Time O(B n) for the bootstrap, O(n) for the delta method.
"""
import math


def _moments(r):
    n = len(r)
    mu = math.fsum(r) / n
    d = [x - mu for x in r]
    m2 = math.fsum(x * x for x in d) / n
    return mu, d, m2


def _sr(r):
    mu, _, m2 = _moments(r)
    return mu / math.sqrt(m2)


def _sd(vals):
    m = math.fsum(vals) / len(vals)
    return math.sqrt(math.fsum((v - m) ** 2 for v in vals) / (len(vals) - 1)), m


def _influence(r):
    mu, d, m2 = _moments(r)
    s = math.sqrt(m2)
    sr = mu / s
    return sr, [x / s - sr * (x * x - m2) / (2 * m2) for x in d]


def bootstrap_sharpe_se(returns, resamples):
    if len(returns) < 2 or _moments(returns)[2] == 0:
        return None
    sr = _sr(returns)
    boot = [_sr([returns[i] for i in idx]) for idx in resamples]
    se, m = _sd(boot)
    return [sr, m - sr, se]


def delta_sharpe_se(returns):
    n = len(returns)
    if n < 2:
        return None
    mu, d, m2 = _moments(returns)
    if m2 == 0:
        return None
    sr = mu / math.sqrt(m2)
    g = math.fsum(x ** 3 for x in d) / n / m2 ** 1.5
    k = math.fsum(x ** 4 for x in d) / n / m2 ** 2
    return math.sqrt(max(1 - g * sr + (k - 1) * sr * sr / 4, 0.0) / n)


def sharpe_difference(r1, r2, resamples):
    n = len(r1)
    if n < 2 or _moments(r1)[2] == 0 or _moments(r2)[2] == 0:
        return None
    sr1, if1 = _influence(r1)
    sr2, if2 = _influence(r2)
    se_delta = math.sqrt(math.fsum((a - b) ** 2 for a, b in zip(if1, if2)) / n / n)
    boot = [_sr([r1[i] for i in idx]) - _sr([r2[i] for i in idx]) for idx in resamples]
    se_boot, _ = _sd(boot)
    return [sr1 - sr2, se_delta, se_boot]
