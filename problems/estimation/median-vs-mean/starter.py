def are_contaminated(eps: float, k: float) -> float:
    """Asymptotic efficiency of the sample median relative to the mean for (1 - eps) N(0, 1) + eps N(0, k^2)."""
    pass


def are_student_t(nu: float) -> float:
    """The same for a Student t with nu degrees of freedom, or None if the mean has infinite variance."""
    pass


def breakeven_contamination(k: float) -> float:
    """Follow-up: the smallest eps in (0, 1) at which the median is at least as efficient as the mean, or None."""
    pass
