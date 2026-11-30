"""The Epps effect, exactly, for previous-tick sampling of two assets that trade at random times.

Model: latent log prices move every step u by (e^a_u, e^b_u), unit variances, correlation rho. Asset a prints at
each step with probability p_a (b with p_b), independently of everything else; the observed price is the latent
price at the last print. Sampling every k steps, the return of a over (t, t+k] is the latent move over
(tau_a1, tau_a2], tau_a1 = last print <= t, tau_a2 = last print <= t + k. So
    E[r_a r_b] = rho * E[#{u : tau_a1 < u <= tau_a2 and tau_b1 < u <= tau_b2}]
and, by independence of the two print processes, the expected count is sum_u P_a(u) P_b(u) with (q = 1 - p)
    u in (t, t+k], j = t + k - u in 0..k-1:   P(u covered) = 1 - q^(j+1)      (a print somewhere in [u, t+k])
    u <= t, m = t - u + 1 >= 1:                P(u covered) = q^m (1 - q^k)    (no print in [u, t], one in (t, t+k])
    E[count] = sum_{j<k} (1 - qa^(j+1)) (1 - qb^(j+1)) + (1 - qa^k)(1 - qb^k) qa qb / (1 - qa qb).
The same argument for one asset gives E[r_a^2] = k exactly (variance is not biased), so the ratio of expected
realised covariance to expected realised variances is rho E[count] / k. For large k, E[count] = k - D + o(1) with
D = qa/pa + qb/pb - 2 qa qb / (1 - qa qb): the correlation recovers like 1 - D/k.

Time O(k) (O(K) for the scan in sampling_for). Space O(1).
"""


def expected_overlap(pa, pb, k):
    qa, qb = 1 - pa, 1 - pb
    s, ta, tb = 0.0, qa, qb
    for _ in range(k):
        s += (1 - ta) * (1 - tb)
        ta *= qa
        tb *= qb
    qk_a, qk_b = ta / qa if qa else 0.0, tb / qb if qb else 0.0          # qa^k, qb^k
    q2 = qa * qb
    return s + (1 - qk_a) * (1 - qk_b) * q2 / (1 - q2)


def epps_correlation(rho, pa, pb, k):
    return rho * expected_overlap(pa, pb, k) / k


def sampling_for(pa, pb, frac):
    qa, qb = 1 - pa, 1 - pb
    q2 = qa * qb
    s, ta, tb, k = 0.0, qa, qb, 0
    while k < 10 ** 7:
        k += 1
        s += (1 - ta) * (1 - tb)
        ta *= qa
        tb *= qb
        e = s + (1 - ta / qa if qa else 1.0) * (1 - tb / qb if qb else 1.0) * q2 / (1 - q2)
        if e >= frac * k:
            return k
    return None
