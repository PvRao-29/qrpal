def mp_edges(ratio: float, sigma2: float) -> list:
    """[lower, upper] edge of the Marchenko-Pastur support for y = N/T = ratio and noise variance sigma2."""
    pass


def mp_fraction_above(ratio: float, sigma2: float, threshold: float) -> float:
    """Limiting fraction of the N sample eigenvalues that lie strictly above threshold."""
    pass


def mp_quantile_above(ratio: float, sigma2: float, fraction: float) -> float:
    """Follow-up: the level t with mp_fraction_above(ratio, sigma2, t) == fraction, or None."""
    pass
