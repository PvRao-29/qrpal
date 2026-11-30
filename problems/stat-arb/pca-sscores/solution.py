"""Statistical factors by PCA, residual returns, and s-scores (in the style of Avellaneda and Lee).

1. Standardise each stock's returns (sample sd, divisor T - 1); C = Z'Z / (T - 1) is the correlation matrix.
2. Eigen-decompose C (cyclic Jacobi rotations); v_1..v_k are the eigenvectors of the k largest eigenvalues.
3. Eigenportfolio j holds v_ji / sd_i dollars of stock i (inverse-volatility weights): F_tj = sum_i v_ji r_ti / sd_i.
4. Regress each stock on (1, F_1..F_k) by OLS (normal equations); the residuals are the idiosyncratic returns.
   They depend only on span(1, F), which is span(1, Z v_1, ..., Z v_k): the signs of the eigenvectors (and any
   rotation inside a repeated top eigenvalue) do not matter, which is why the problem needs a gap after lambda_k.
5. s-score: the cumulative residual X_t = sum_{s <= t} e_s is modelled as an OU process: fit X_t = a + b X_{t-1} by
   OLS over the T - 1 pairs, m = a / (1 - b), sigma_eq = sqrt(var(zeta) / (1 - b^2)) with var(zeta) = RSS / (T - 1),
   and s = (X_{T-1} - m) / sigma_eq. With an intercept in step 4 the residuals sum to zero, so X_{T-1} = 0 and the
   s-score is -m / sigma_eq: how far the residual's equilibrium sits from where it ended.

Time O(N^3 sweeps + T N^2 + T N k^2), space O(T N + N^2).
"""
import math


def _jacobi(a):
    n = len(a)
    a = [row[:] for row in a]
    v = [[float(i == j) for j in range(n)] for i in range(n)]
    norm = math.sqrt(sum(x * x for row in a for x in row)) or 1.0
    for _ in range(100):
        off = math.sqrt(sum(a[i][j] ** 2 for i in range(n) for j in range(n) if i != j))
        if off <= 1e-22 * norm:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if a[p][q] == 0:
                    continue
                th = (a[q][q] - a[p][p]) / (2 * a[p][q])
                t = math.copysign(1.0, th) / (abs(th) + math.sqrt(th * th + 1))
                c = 1 / math.sqrt(t * t + 1)
                s = t * c
                for k in range(n):
                    akp, akq = a[k][p], a[k][q]
                    a[k][p], a[k][q] = c * akp - s * akq, s * akp + c * akq
                for k in range(n):
                    apk, aqk = a[p][k], a[q][k]
                    a[p][k], a[q][k] = c * apk - s * aqk, s * apk + c * aqk
                for k in range(n):
                    vkp, vkq = v[k][p], v[k][q]
                    v[k][p], v[k][q] = c * vkp - s * vkq, s * vkp + c * vkq
    return [a[i][i] for i in range(n)], [[v[k][i] for k in range(n)] for i in range(n)]   # eigenvalues, vectors


def _solve(a, b):
    n = len(a)
    m = [row[:] + [x] for row, x in zip(a, b)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        for r in range(c + 1, n):
            f = m[r][c] / m[c][c]
            for j in range(c, n + 1):
                m[r][j] -= f * m[c][j]
    x = [0.0] * n
    for c in range(n - 1, -1, -1):
        x[c] = (m[c][n] - sum(m[c][j] * x[j] for j in range(c + 1, n))) / m[c][c]
    return x


def pca_residuals(returns, k):
    T, N = len(returns), len(returns[0])
    cols = [[returns[t][i] for t in range(T)] for i in range(N)]
    mean = [math.fsum(c) / T for c in cols]
    sd = [math.sqrt(math.fsum((x - m) ** 2 for x in c) / (T - 1)) for c, m in zip(cols, mean)]
    z = [[(x - m) / s for x in c] for c, m, s in zip(cols, mean, sd)]
    corr = [[math.fsum(a * b for a, b in zip(z[i], z[j])) / (T - 1) for j in range(N)] for i in range(N)]
    vals, vecs = _jacobi(corr)
    top = sorted(range(N), key=lambda i: -vals[i])[:k]
    F = [[math.fsum(vecs[j][i] / sd[i] * returns[t][i] for i in range(N)) for t in range(T)] for j in top]
    X = [[1.0] + [f[t] for f in F] for t in range(T)]
    xtx = [[math.fsum(r[a] * r[b] for r in X) for b in range(k + 1)] for a in range(k + 1)]
    res = [[0.0] * N for _ in range(T)]
    for i in range(N):
        beta = _solve(xtx, [math.fsum(r[a] * y for r, y in zip(X, cols[i])) for a in range(k + 1)])
        for t in range(T):
            res[t][i] = cols[i][t] - math.fsum(b * x for b, x in zip(beta, X[t]))
    return res


def s_scores(returns, k):
    res = pca_residuals(returns, k)
    T, N = len(res), len(res[0])
    out = []
    for i in range(N):
        e = [res[t][i] for t in range(T)]
        base = math.fsum((r - math.fsum(c[i] for c in returns) / T) ** 2 for r in (row[i] for row in returns))
        if math.fsum(x * x for x in e) <= 1e-20 * base:
            out.append(None)
            continue
        X, acc = [], 0.0
        for x in e:
            acc += x
            X.append(acc)
        u, w = X[:-1], X[1:]
        ub, wb = math.fsum(u) / len(u), math.fsum(w) / len(w)
        suu = math.fsum((a - ub) ** 2 for a in u)
        if suu == 0:
            out.append(None)
            continue
        b = math.fsum((a - ub) * (c - wb) for a, c in zip(u, w)) / suu
        a0 = wb - b * ub
        rss = math.fsum((c - a0 - b * a) ** 2 for a, c in zip(u, w))
        if not 0 < b < 1 or rss <= 0:
            out.append(None)
            continue
        m = a0 / (1 - b)
        sig = math.sqrt(rss / len(u) / ((1 - b) * (1 + b)))
        out.append((X[-1] - m) / sig)
    return out
