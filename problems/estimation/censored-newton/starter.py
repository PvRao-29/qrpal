def exponential_censored(times: list, observed: list) -> list:
    """[rate, standard error] for right-censored exponential data, or None if nothing failed."""
    pass


def weibull_loglik(times: list, observed: list, shape: float, scale: float) -> float:
    """Part 2: the censored Weibull log-likelihood at (shape, scale)."""
    pass


def weibull_censored(times: list, observed: list) -> list:
    """Part 2: [shape, scale, se_shape, se_scale] at the MLE, standard errors from the observed information."""
    pass
