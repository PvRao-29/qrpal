"""Repeated diagnostic tests.

Work in odds. Each result multiplies the odds of disease by its likelihood ratio

    positive:  sensitivity / (1 - specificity)          negative:  (1 - sensitivity) / specificity

and because the tests are conditionally independent given the true status, the ratios just multiply (so the
order of the results does not matter). The code below does the same update one result at a time in
probability form, p <- p*a / (p*a + (1-p)*b), which is the odds update written out and never divides by zero.

Follow-up: after k positives the odds are prior_odds * LR^k with LR = sensitivity / (1 - specificity). They can
only grow if LR > 1 (and the prior is not 0), in which case the smallest k with odds >= target odds is

    k = ceil( log(target_odds / prior_odds) / log(LR) ).

Time O(len(results)) for the posterior, O(1) for the follow-up. Space O(1).
"""
import math
from typing import List, Optional


def posterior_after_tests(prevalence: float, sensitivity: float, specificity: float, results: List[bool]) -> float:
    p = prevalence
    for positive in results:
        if positive:
            a, b = sensitivity, 1.0 - specificity        # P(result | sick), P(result | healthy)
        else:
            a, b = 1.0 - sensitivity, specificity
        p = p * a / (p * a + (1.0 - p) * b)
    return p


def positives_needed(prevalence: float, sensitivity: float, specificity: float, target: float) -> Optional[int]:
    if prevalence >= target:
        return 0
    if prevalence <= 0.0 or sensitivity <= 1.0 - specificity:
        return None                                      # a positive result never raises the posterior
    lr = sensitivity / (1.0 - specificity)
    prior_odds = prevalence / (1.0 - prevalence)
    target_odds = target / (1.0 - target)
    k = max(1, math.ceil(math.log(target_odds / prior_odds) / math.log(lr)))
    # the logarithms can be an ulp off right at an integer, so settle it with the odds themselves
    while k > 1 and prior_odds * lr ** (k - 1) >= target_odds:
        k -= 1
    while prior_odds * lr ** k < target_odds:
        k += 1
    return k
