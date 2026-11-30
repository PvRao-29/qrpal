def tilted_family(values: list, weights: list, eta: float) -> list:
    """[A(eta), mean, variance] of the tilted distribution p(x) = h(x) exp(eta x - A(eta))."""
    pass


def tilted_log_lr(values: list, weights: list, xs: list, eta1: float, eta0: float) -> float:
    """Follow-up: log of P(xs | eta1) / P(xs | eta0) for an iid sample xs."""
    pass


def tilted_mle(values: list, weights: list, xs: list) -> float:
    """Follow-up: the maximum-likelihood eta for the sample xs, or None if no finite maximiser exists."""
    pass
