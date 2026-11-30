def variance_decomposition(groups: list) -> list:
    """[within, between, total] with population (divide-by-count) variances, weighted by group size."""
    pass


def variance_explained(groups: list) -> float:
    """Follow-up: between / total. None if the total variance is zero."""
    pass


def mixture_variance(weights: list, means: list, sds: list) -> float:
    """Follow-up: variance of a draw from component g (probability weights[g], mean means[g], sd sds[g])."""
    pass
