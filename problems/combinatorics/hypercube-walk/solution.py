"""Random walk on the d-dimensional hypercube, reduced to its distance from the target.

Each step flips one of the d coordinates chosen uniformly. Only the Hamming distance i to the target matters (the
walk is symmetric under permuting coordinates), and it is a birth-death chain: i -> i - 1 with probability i/d,
i -> i + 1 with probability (d - i)/d.

Hitting time. Let t_i be the expected time to go from distance i to distance i - 1. From i, one step, then either
done (i/d) or at i + 1, from where it takes t_{i+1} to come back to i and t_i more:
    t_i = 1 + ((d - i)/d)(t_{i+1} + t_i)   =>   t_i = (d + (d - i) t_{i+1}) / i,     t_d = 1.
Then E[hit from distance s] = t_1 + ... + t_s. Backward recursion of positive terms: no cancellation.

Escape (hit the far corner before returning). After the first step the walk is at distance 1 from the start. For a
birth-death chain the probability of reaching d before 0 from 1 is 1 / sum_{k=0}^{d-1} rho_k with
rho_k = prod_{j=1}^{k} (down_j / up_j) = prod j/(d - j) = 1 / C(d - 1, k). So P = 1 / sum_k 1/C(d - 1, k).
(Electrically: P = 1 / (d R_eff), and R_eff is a sum over layers of 1/(number of edges between layers).)

Ehrenfest absorption (follow-up): expected time to reach weight 0 or weight d from weight w. Solving the tridiagonal
system E_i = 1 + (i/d) E_{i-1} + ((d - i)/d) E_{i+1} by elimination in floats is unstable here (errors grow like the
answer, about 2^d). Instead use the birth-death Green function: with scale increments rho_k = 1/C(d - 1, k),
S(i) = sum_{k<i} rho_k and R(i) = sum_{k>=i} rho_k, the expected number of visits to j before absorption from w is
    G(w, j) = S(min(w, j)) R(max(w, j)) / (S(d) up_j rho_j),     up_j = (d - j)/d,
and E_w = sum_j G(w, j). Every quantity is a sum or product of positive numbers.

Time O(d) for each function; space O(d).
"""


def hitting_time(d, s):
    if s == 0:
        return 0.0
    t = [0.0] * (d + 2)
    t[d] = 1.0
    for i in range(d - 1, 0, -1):
        t[i] = (d + (d - i) * t[i + 1]) / i
    return sum(t[1:s + 1])


def escape_prob(d):
    # sum_k 1/C(d-1, k), pairing k with d-1-k (the terms are symmetric); the middle terms underflow harmlessly
    total, inv, k = 0.0, 1.0, 0
    while 2 * k <= d - 1:
        total += inv if 2 * k == d - 1 else 2 * inv
        if d - 1 - k == 0:
            break
        inv = inv * (k + 1) / (d - 1 - k)
        k += 1
    return 1.0 / total


def ehrenfest_absorb(d, w):
    if w <= 0 or w >= d:
        return 0.0
    # rho_k = 1 / C(d-1, k) for k = 0..d-1; S[i] = sum_{k<i} rho_k (scale function), R[i] = sum_{k>=i} rho_k
    rho = [1.0] * d
    for k in range(1, d):
        rho[k] = rho[k - 1] * k / (d - k)
    S = [0.0] * (d + 1)
    for i in range(d):
        S[i + 1] = S[i] + rho[i]
    R = [0.0] * (d + 1)
    for i in range(d - 1, -1, -1):
        R[i] = R[i + 1] + rho[i]
    total = 0.0
    for j in range(1, d):
        lo, hi = min(w, j), max(w, j)
        up = (d - j) / d
        total += (S[lo] / S[d]) * R[hi] / (up * rho[j])
    return total
