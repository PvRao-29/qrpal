def geometric_asian_call(S: float, K: float, T: float, r: float, q: float, sigma: float, n: int) -> float:
    """Exact price of a call on the geometric average of n equally spaced fixings."""
    pass


def asian_mc(S: float, K: float, T: float, r: float, q: float, sigma: float, normals: list) -> list:
    """[estimate, standard error] of the arithmetic-average call from the given normals."""
    pass


def asian_cv(S: float, K: float, T: float, r: float, q: float, sigma: float, normals: list) -> list:
    """[estimate, standard error] with the geometric call as control variate."""
    pass
