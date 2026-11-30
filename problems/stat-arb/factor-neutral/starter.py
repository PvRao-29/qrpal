def neutralise(alpha: list, exposures: list) -> list:
    """alpha minus its OLS projection on the exposure columns (B'h = 0); None if the exposures are collinear."""
    pass


def neutral_mv_portfolio(alpha: list, exposures: list, idio_var: list) -> list:
    """Follow-up: argmax h'alpha - h'Dh/2 subject to B'h = 0, D = diag(idio_var); None if the exposures are collinear."""
    pass
