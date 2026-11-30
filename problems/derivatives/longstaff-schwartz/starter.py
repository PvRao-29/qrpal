def lsm_put(S0: float, K: float, r: float, dt: float, paths: list) -> float:
    """Longstaff-Schwartz price of the American put on the given paths."""
    pass


def lsm_stopping(S0: float, K: float, r: float, dt: float, paths: list) -> list:
    """Per path, the index of its cash-flow date (0 if none)."""
    pass


def lsm_out_of_sample(S0: float, K: float, r: float, dt: float, train: list, test: list) -> float:
    """Follow-up: the rule fitted on train, applied to test."""
    pass
