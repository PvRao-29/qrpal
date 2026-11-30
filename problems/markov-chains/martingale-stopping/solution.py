"""Variance of the exit time of a +-1 walk from 0, stopped at +a or -b.

Fair walk. Four martingales: S_n, S_n^2 - n, S_n^3 - 3 n S_n and S_n^4 - 6 n S_n^2 + 3 n^2 + 2 n (the coefficients of
theta^1..theta^4 in exp(theta S_n) / cosh(theta)^n). Stop them at tau, where S_tau is a (prob P_A = b / (a + b))
or -b. Write T_A = E[tau; S_tau = a], T_B = E[tau; S_tau = -b]:

    E[tau] = T_A + T_B = a b                                   (S^2 - n)
    a T_A - b T_B = E[tau S_tau] = E[S_tau^3] / 3              (S^3 - 3 n S)
    3 E[tau^2] = 6 (a^2 T_A + b^2 T_B) - E[S_tau^4] - 2 E[tau] (S^4 - 6 n S^2 + 3 n^2 + 2 n)

which works out to T_A = a b (a + 2 b) / (3 (a + b)) and Var(tau) = a b (a^2 + b^2 - 2) / 3.

Biased walk, mu = p - q != 0, sigma^2 = 4 p q, r = q / p. Martingales: r^{S_n} (exit side), S_n - mu n (Wald),
r^{S_n} (S_n + mu n) (the theta-derivative of exp(theta S_n) / phi(theta)^n at the root where phi = 1) and
(S_n - mu n)^2 - sigma^2 n (Wald's second identity). With R = r^(a + b):

    P_A = (1 - r^b) / (1 - R),        E[tau] = (a P_A - b P_B) / mu
    r^a (a P_A + mu T_A) + r^-b (-b P_B + mu T_B) = 0   and   mu (T_A + T_B) = a P_A - b P_B
    =>  E[D; A] := a P_A - mu T_A = 2 r^b (b (1 - r^a) - a r^a (1 - r^b)) / (1 - R)^2,     D = S_tau - mu tau.

tau = (S_tau - D) / mu, E[D] = 0, E[D^2] = sigma^2 E[tau] and Cov(S_tau, D) = (a + b) E[D; A], so

    Var(tau) = (sigma^2 E[tau] + (a + b)^2 P_A P_B - 2 (a + b) E[D; A]) / mu^2.

Mirroring the walk (swap a and b, p and q) leaves Var(tau) unchanged, so take p > 1/2: then r < 1 and every power
of r lies in (0, 1], with no overflow for barriers of 10^7. The 1 - r^k are computed with expm1 so they keep their
digits when r^k is close to 1.

Time O(1), space O(1).
"""
import math


def exit_time_variance(a, b):
    return float(a * b * (a * a + b * b - 2) // 3)


def biased_exit_time_variance(a, b, p):
    if p < 0.5:                                    # mirror: the walk -S has up-probability 1 - p and barriers b, a
        a, b, p = b, a, 1.0 - p
    q = 1.0 - p
    mu = p - q
    s2 = 4.0 * p * q
    L = math.log1p((q - p) / p)                    # ln(q / p) < 0
    ra, rb = math.exp(a * L), math.exp(b * L)
    om_a, om_b, om_r = -math.expm1(a * L), -math.expm1(b * L), -math.expm1((a + b) * L)   # 1 - r^a, 1 - r^b, 1 - R
    pa = om_b / om_r
    pb = rb * om_a / om_r
    mean = (a * om_b - b * rb * om_a) / om_r / mu
    eda = 2.0 * rb * (b * om_a - a * ra * om_b) / (om_r * om_r)
    return (s2 * mean + (a + b) ** 2 * pa * pb - 2.0 * (a + b) * eda) / (mu * mu)
