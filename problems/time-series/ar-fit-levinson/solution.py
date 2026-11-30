"""Yule-Walker AR(p) fit by the Levinson-Durbin recursion, and the partial autocorrelations.

Autocovariances (biased, overall mean, divisor n at every lag):
    g_h = (1/n) * sum_{t=h}^{n-1} (x_t - xbar)(x_{t-h} - xbar),      h = 0..L

Yule-Walker equations for order k:  sum_{j=1}^{k} a_{k,j} g_{|i-j|} = g_i  (i = 1..k), a Toeplitz system.

Levinson-Durbin builds order k from order k-1 in O(k). Because the matrix is symmetric Toeplitz, the reversed
solution solves the reversed system, so try a_k = (a_{k-1} - kappa * reverse(a_{k-1}), kappa). The first k-1
equations then hold for any kappa, and the last one fixes it:

    v_0 = g_0
    kappa_k = (g_k - sum_{j=1}^{k-1} a_{k-1,j} g_{k-j}) / v_{k-1}
    a_{k,j} = a_{k-1,j} - kappa_k * a_{k-1,k-j}       (j = 1..k-1),      a_{k,k} = kappa_k
    v_k = v_{k-1} * (1 - kappa_k^2)                     (one-step prediction error variance)

kappa_k = a_{k,k} is the lag-k partial autocorrelation. The biased g's form a positive definite sequence when
g_0 > 0, so every v_k > 0 and |kappa_k| < 1: the fitted AR polynomial is always stationary.

Time O(n*p) for the autocovariances plus O(p^2) for the recursion (a general solve would be O(p^3)); space O(p).
"""


def autocovariances(xs, max_lag):
    n = len(xs)
    if max_lag >= n:
        return None
    mean = sum(xs) / n
    d = [x - mean for x in xs]
    return [sum(d[t] * d[t - h] for t in range(h, n)) / n for h in range(max_lag + 1)]


def _levinson(g, p):
    """Coefficients of orders 1..p; yields (a_k, kappa_k) for each k."""
    a, v = [], g[0]
    for k in range(1, p + 1):
        kappa = (g[k] - sum(a[j] * g[k - 1 - j] for j in range(k - 1))) / v
        a = [a[j] - kappa * a[k - 2 - j] for j in range(k - 1)] + [kappa]
        v *= 1 - kappa * kappa
        yield a, kappa


def yule_walker(xs, p):
    g = autocovariances(xs, p)
    if g is None or max(xs) == min(xs):          # a constant series has g_0 = 0: nothing to fit
        return None
    a = []
    for a, _ in _levinson(g, p):
        pass
    return a


def pacf(xs, max_lag):
    g = autocovariances(xs, max_lag)
    if g is None or max(xs) == min(xs):
        return None
    return [kappa for _, kappa in _levinson(g, max_lag)]
