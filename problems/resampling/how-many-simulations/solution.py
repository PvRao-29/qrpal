"""Monte Carlo sample sizes.

An average of n iid paths with per-path variance V has standard error sqrt(V / n). The half-width z sqrt(V / n) is
at most eps exactly when n >= z^2 V / eps^2, so the answer is max(1, ceil(z^2 V / eps^2)).

- A probability: V = p (1 - p). Absolute target eps: n = z^2 p (1 - p) / eps^2, largest at p = 1/2.
- Relative target rel * p: n = z^2 (1 - p) / (p rel^2), about z^2 / (p rel^2) for a rare event: the number of
  paths that must *hit* is about z^2 / rel^2 (400 for 10% at z = 2), whatever p is.
- A difference of two averages over the same n paths: V = sd1^2 + sd2^2 - 2 rho sd1 sd2 (rho = 0 for
  independent random numbers). Written as (sd1 - sd2)^2 + 2 (1 - rho) sd1 sd2 it has no cancellation when
  rho is near 1, where common random numbers pay off most.

Time and space O(1).
"""
import math


def _paths(v, eps, z):
    return max(1, math.ceil(z * z * v / (eps * eps)))


def sims_needed(p, eps, z):
    return _paths(p * (1 - p), eps, z)


def sims_needed_relative(p, rel, z):
    if p == 0:
        return None
    return max(1, math.ceil(z * z * (1 - p) / (p * rel * rel)))


def sims_needed_difference(sd1, sd2, rho, eps, z):
    v_ind = sd1 * sd1 + sd2 * sd2
    v_crn = (sd1 - sd2) ** 2 + 2 * (1 - rho) * sd1 * sd2
    return [_paths(v_ind, eps, z), _paths(v_crn, eps, z)]
