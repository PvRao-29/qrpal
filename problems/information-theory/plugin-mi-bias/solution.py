"""The bias of plug-in entropy and mutual information, exactly, and the Miller-Madow correction. Nats throughout.

Plug-in entropy of a sample of size n with counts c_i: H_hat = -sum_i (c_i/n) ln(c_i/n). The counts are
multinomial, but H_hat is a SUM of functions of one count each, so by linearity
    E[H_hat] = -sum_i E[(c_i/n) ln(c_i/n)],   c_i ~ Binomial(n, p_i),
an O(n) sum per symbol instead of a sum over all multinomial outcomes. Binomial probabilities come from the
log-space recurrence ln P(c + 1) = ln P(c) + ln((n - c)/(c + 1)) + ln(p/(1 - p)), started at n log1p(-p).

Plug-in MI = H_hat(X) + H_hat(Y) - H_hat(X, Y): the marginal counts are multinomial with the marginal
probabilities, so E[I_hat] = E H_hat(X) + E H_hat(Y) - E H_hat(XY), three sums of the same kind.

Miller-Madow: E[H_hat] = H - (K - 1)/(2n) + O(1/n^2) for K symbols of positive probability (second-order Taylor
expansion of -x ln x around p_i, Var(c_i/n) = p_i(1 - p_i)/n). The correction adds (K_hat - 1)/(2n) with K_hat the
number of symbols seen. E[K_hat] = sum_i (1 - (1 - p_i)^n), so E[H_MM] is exact too. For MI the three corrections
combine: I_MM = I_hat + ((Kx - 1) + (Ky - 1) - (Kxy - 1)) / (2n).

Time O(n m) for m cells; space O(1) beyond the input.
"""
import math


def _e_xlogx(p, n):
    """E[(c/n) ln(c/n)] for c ~ Binomial(n, p)."""
    if p <= 0 or p >= 1:
        return 0.0                     # c is 0 or n: the term is 0
    lr = math.log(p) - math.log1p(-p)
    lp = n * math.log1p(-p)            # ln P(c = 0)
    terms = []
    for c in range(1, n + 1):
        lp += math.log((n - c + 1) / c) + lr
        x = c / n
        terms.append(math.exp(lp) * x * math.log(x))
    return math.fsum(terms)


def _norm(w):
    tot = math.fsum(w)
    return [v / tot for v in w]


def expected_plugin_entropy(p, n):
    p = _norm(p)
    return -math.fsum(_e_xlogx(pi, n) for pi in p)


def _plugin(counts):
    n = sum(counts)
    return -math.fsum(c / n * math.log(c / n) for c in counts if c > 0)


def miller_madow(counts):
    n = sum(counts)
    k = sum(1 for c in counts if c > 0)
    return _plugin(counts) + (k - 1) / (2 * n)


def expected_plugin_mi(joint, n):
    cells = _norm([v for row in joint for v in row])
    r, c = len(joint), len(joint[0])
    px = [math.fsum(cells[i * c:(i + 1) * c]) for i in range(r)]
    py = [math.fsum(cells[i * c + j] for i in range(r)) for j in range(c)]
    e = lambda ps: -math.fsum(_e_xlogx(q, n) for q in ps)
    return e(px) + e(py) - e(cells)


def expected_mm_entropy(p, n):
    p = _norm(p)
    ek = math.fsum(-math.expm1(n * math.log1p(-pi)) if pi < 1 else 1.0 for pi in p if pi > 0)
    return expected_plugin_entropy(p, n) + (ek - 1) / (2 * n)


def mm_mutual_information(table):
    rows = [sum(r) for r in table]
    cols = [sum(table[i][j] for i in range(len(table))) for j in range(len(table[0]))]
    cells = [v for r in table for v in r]
    n = sum(cells)
    k = lambda cs: sum(1 for v in cs if v > 0)
    i_hat = _plugin(rows) + _plugin(cols) - _plugin(cells)
    return i_hat + ((k(rows) - 1) + (k(cols) - 1) - (k(cells) - 1)) / (2 * n)
