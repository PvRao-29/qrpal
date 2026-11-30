"""What estimating the means costs a mean-variance investor, and when 1/N wins.

Excess returns r_t ~ N(mu, S) i.i.d., S known, mu estimated by the sample mean of T periods: m ~ N(mu, S/T).
Utility of a position w (rest in cash): U(w) = w'mu - (g/2) w'Sw. With theta2 = mu'S^-1 mu:
- true optimum w* = S^-1 mu / g, U* = theta2 / (2g);
- plug-in w = S^-1 m / g: U(w) = (mu'S^-1 m)/g - (m'S^-1 m)/(2g). E[m] = mu and
  E[m'S^-1 m] = theta2 + tr(S^-1 S / T) = theta2 + N/T, so E[U] = (theta2 - N/T) / (2g): the loss N/(2gT) does
  not depend on mu or S at all.
- 1/N scaled optimally (c 1 with the best c, as if its own mean and variance were known): U = theta_e2 / (2g),
  theta_e2 = (1'mu)^2 / (1'S1), the squared Sharpe ratio of the equal-weighted portfolio.
Plug-in beats 1/N in expectation iff theta2 - theta_e2 > N/T. Computed without cancellation: with
c = 1'mu / 1'S1 and rr = mu - c S 1 (so 1'rr = 0), theta2 = c^2 1'S1 + rr'S^-1 rr, hence
theta2 - theta_e2 = rr'S^-1 rr. Breakeven: the smallest integer T > N / (rr'S^-1 rr).
Shrinking the plug-in by k: E[U(k w)] = (k theta2 - k^2 (theta2 + N/T)/2) / g, best k = theta2/(theta2 + N/T).

One Cholesky solve: O(N^3) time, O(N^2) space.
"""
import math


def _cholesky(S):
    n = len(S)
    top = max(S[i][i] for i in range(n))
    if top <= 0:
        return None
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = S[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                if s <= 1e-10 * top:
                    return None
                L[i][i] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j]
    return L


def _solve(L, b):
    n = len(L)
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def _theta2(mu, cov):
    L = _cholesky(cov)
    if L is None:
        return None
    return sum(a * b for a, b in zip(mu, _solve(L, mu))), L


def plugin_utility(mu, cov, gamma, n_obs):
    t = _theta2(mu, cov)
    if t is None:
        return None
    return (t[0] - len(mu) / n_obs) / (2 * gamma)


def equal_weight_utility(mu, cov, gamma):
    if _cholesky(cov) is None:
        return None
    n = len(mu)
    s1 = sum(cov[i][j] for i in range(n) for j in range(n))
    return sum(mu) ** 2 / s1 / (2 * gamma)


def breakeven_obs(mu, cov):
    t = _theta2(mu, cov)
    if t is None:
        return None
    theta2, L = t
    n = len(mu)
    S1 = [sum(cov[i]) for i in range(n)]
    c = sum(mu) / sum(S1)
    rr = [m - c * s for m, s in zip(mu, S1)]
    gap = sum(a * b for a, b in zip(rr, _solve(L, rr)))
    if gap <= 1e-12 * theta2:
        return None
    return math.floor(n / gap) + 1


def shrunk_plugin(mu, cov, gamma, n_obs):
    t = _theta2(mu, cov)
    if t is None:
        return None
    theta2, q = t[0], t[0] + len(mu) / n_obs
    k = theta2 / q
    return [k, theta2 * theta2 / q / (2 * gamma)]
