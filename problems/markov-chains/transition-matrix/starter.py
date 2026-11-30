def step(P: list, dist: list) -> list:
    """The distribution one step later: the row vector dist times the matrix P."""
    pass


def n_step(P: list, i: int, j: int, n: int) -> float:
    """P(X_n = j | X_0 = i): the (i, j) entry of P^n."""
    pass


def two_state_n_step(a: float, b: float, n: int) -> list:
    """Follow-up: P^n for the chain [[1 - a, a], [b, 1 - b]], as a list of two rows, for n up to 10^9."""
    pass
