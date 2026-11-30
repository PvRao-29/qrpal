def edgeworth_cdf(x: float, n: int, skew: float, exkurt: float, terms: int) -> float:
    """Edgeworth approximation to P(S_n <= x) with `terms` correction orders (0, 1 or 2)."""
    pass


def cornish_fisher_quantile(p: float, n: int, skew: float, exkurt: float, terms: int) -> float:
    """Cornish-Fisher approximation to the p-quantile of S_n with `terms` correction orders."""
    pass


def gamma_mean_cdf(x: float, n: int, shape: float) -> float:
    """Follow-up: exact P(S_n <= x) for n iid Gamma(shape, 1) observations."""
    pass
