def ex_ante_ir(alphas: list, vols: list, weights: list) -> float:
    """Expected active return over active risk of the weights, with independent residual risks; None if no risk."""
    pass


def transfer_coefficient(alphas: list, vols: list, weights: list) -> float:
    """How much of the best achievable IR these weights capture; None if undefined."""
    pass


def long_only_active(alphas: list, vols: list, bench: list, risk_aversion: float) -> list:
    """Follow-up: optimal active weights with sum 0 and w_i >= -bench_i."""
    pass
