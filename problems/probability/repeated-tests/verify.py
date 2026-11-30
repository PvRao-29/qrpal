"""Independent oracle for repeated-tests, in exact fractions.

- posterior: the joint probability of each status with the whole sequence of results at once,
  P(sick) prod P(r_i | sick) against P(healthy) prod P(r_i | healthy), normalised once (no sequential update);
- positives_needed: search k = 0, 1, 2, ... computing the exact posterior after k positives, until it reaches the
  target; if a positive is not evidence for the condition (exact likelihood ratio <= 1) or the prevalence is 0,
  and the prior is below the target, the answer is None.
"""
from fractions import Fraction as F


def _post(prev, sens, spec, results):
    sick, healthy = F(prev), 1 - F(prev)
    for r in results:
        sick *= F(sens) if r else 1 - F(sens)
        healthy *= (1 - F(spec)) if r else F(spec)
    return sick / (sick + healthy)


def posterior_after_tests(prevalence, sensitivity, specificity, results):
    return float(_post(prevalence, sensitivity, specificity, results))


def positives_needed(prevalence, sensitivity, specificity, target):
    t = F(target)
    if F(prevalence) >= t:
        return 0
    if F(prevalence) == 0 or F(sensitivity) <= 1 - F(specificity):
        return None
    k = 0
    while _post(prevalence, sensitivity, specificity, [True] * k) < t:
        k += 1
    return k
