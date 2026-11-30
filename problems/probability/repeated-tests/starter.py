from typing import List, Optional


def posterior_after_tests(prevalence: float, sensitivity: float, specificity: float, results: List[bool]) -> float:
    """P(has the condition | the listed test results); True = positive, tests conditionally independent."""
    pass


def positives_needed(prevalence: float, sensitivity: float, specificity: float, target: float) -> Optional[int]:
    """Follow-up: fewest positive results in a row that lift the posterior to at least `target`, or None if never."""
    pass
