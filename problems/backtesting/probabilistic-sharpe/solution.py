"""Probabilistic Sharpe ratio and minimum track record length.

The estimated per-period Sharpe ratio SR of T returns with skewness g3 and kurtosis g4 is approximately normal
around the true value, with standard deviation

    se = sqrt( (1 - g3 * SR + (g4 - 1) / 4 * SR^2) / (T - 1) )

(normal returns, g3 = 0 and g4 = 3, give the familiar (1 + SR^2 / 2) / (T - 1)). So

    PSR(SR*) = Phi( (SR - SR*) / se )            1 - (one-sided p-value of "true SR <= SR*")

(PSR is a frequentist confidence level. Reading it as P(true SR > SR* | data) needs a prior: with a flat prior
and the normal approximation the numbers coincide. The standard error assumes serially independent returns.)

and PSR = Phi(z) exactly when (SR - SR*) * sqrt(T - 1) = z * sqrt(1 - g3 SR + (g4 - 1) / 4 SR^2):

    T_min = 1 + (1 - g3 * SR + (g4 - 1) / 4 * SR^2) * (z / (SR - SR*))^2

From data: SR = mean / sample sd (n - 1); g3 = m3 / m2^1.5 and g4 = m4 / m2^2 with m_k the central moments that
divide by n; T = n.

Time O(n) for psr_from_returns, O(1) otherwise.
"""
import math


def _radicand(sr, skew, kurt):
    return 1.0 - skew * sr + (kurt - 1.0) / 4.0 * sr * sr


def _phi_cdf(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def sharpe_std_error(sr, skew, kurt, t):
    return math.sqrt(_radicand(sr, skew, kurt) / (t - 1.0))


def psr(sr, benchmark_sr, skew, kurt, t):
    return _phi_cdf((sr - benchmark_sr) / sharpe_std_error(sr, skew, kurt, t))


def psr_from_returns(returns, benchmark_sr):
    n = len(returns)
    if n < 2 or min(returns) == max(returns):
        return None
    mean = math.fsum(returns) / n
    dev = [r - mean for r in returns]
    m2 = math.fsum(d * d for d in dev) / n
    m3 = math.fsum(d ** 3 for d in dev) / n
    m4 = math.fsum(d ** 4 for d in dev) / n
    sample_sd = math.sqrt(m2 * n / (n - 1))
    return psr(mean / sample_sd, benchmark_sr, m3 / m2 ** 1.5, m4 / (m2 * m2), n)


def min_track_record(sr, benchmark_sr, skew, kurt, z):
    if sr <= benchmark_sr:
        return None
    return 1.0 + _radicand(sr, skew, kurt) * (z / (sr - benchmark_sr)) ** 2
