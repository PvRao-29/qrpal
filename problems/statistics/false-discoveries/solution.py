"""Multiple testing: Bonferroni and Benjamini-Hochberg.

bonferroni: reject p_i <= alpha / m. By the union bound the chance of any false rejection is at most
(number of true nulls) * alpha / m <= alpha, whatever the dependence between the tests.

benjamini_hochberg: if you reject everything with p <= t, about m * t true nulls slip through at most, out
of R(t) = #{p_i <= t} rejections, so the false-discovery share is estimated by m t / R(t). BH takes the
largest cut-off t among the observed p-values where that estimate is still <= q. At t = p_(k) there are k
rejections, so the condition reads p_(k) <= k q / m, and "largest t" means the LARGEST k that satisfies it.
Everything up to that rank is rejected, including p-values that sit above their own line.

bh_adjusted: the smallest q at which hypothesis (i) is rejected. It is rejected as soon as any rank j >= i
passes its line, i.e. q >= m p_(j) / j for some j >= i:  adj_(i) = min_{j >= i} m p_(j) / j, a running minimum
taken from the largest p-value downwards. (j = m gives p_(m) <= 1, so no extra cap is needed.)

Time O(m log m) for the sort, space O(m).
"""


def bonferroni(pvalues, alpha):
    m = len(pvalues)
    return [i for i, p in enumerate(pvalues) if p <= alpha / m]


def benjamini_hochberg(pvalues, q):
    m = len(pvalues)
    order = sorted(range(m), key=lambda i: pvalues[i])
    k = 0
    for rank, i in enumerate(order, start=1):
        if pvalues[i] <= rank * q / m:
            k = rank                      # keep going: a later rank may pass even if this one fails
    return sorted(order[:k])


def bh_adjusted(pvalues):
    m = len(pvalues)
    order = sorted(range(m), key=lambda i: pvalues[i])
    out = [0.0] * m
    running = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        running = min(running, m * pvalues[i] / rank)
        out[i] = running
    return out
