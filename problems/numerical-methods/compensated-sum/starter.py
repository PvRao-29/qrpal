def kahan_sum(xs: list) -> float:
    """Kahan's compensated sum. No math.fsum, fractions or decimal."""
    pass


def pairwise_sum(xs: list) -> float:
    """Sum of the left half (split at n // 2) plus sum of the right half, recursively."""
    pass


def neumaier_sum(xs: list) -> float:
    """Follow-up: Neumaier's compensated sum, robust when a term is larger than the running sum."""
    pass


def summation_errors(xs: list) -> list:
    """Follow-up: [plain loop - exact sum, kahan_sum - exact sum], each difference rounded once to a double."""
    pass
