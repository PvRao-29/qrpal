def mc_delta(S: float, K: float, T: float, r: float, q: float, sigma: float, normals: list, method: str) -> float:
    """Monte Carlo delta of a European call, method "pathwise" or "lr"."""
    pass


def mc_vega(S: float, K: float, T: float, r: float, q: float, sigma: float, normals: list, method: str) -> float:
    """Monte Carlo vega of a European call, method "pathwise" or "lr"."""
    pass


def mc_stderr(S: float, K: float, T: float, r: float, q: float, sigma: float, normals: list, greek: str,
              method: str) -> float:
    """Part 2: standard error of the estimator for greek "delta" or "vega"."""
    pass


def digital_delta(S: float, K: float, T: float, r: float, q: float, sigma: float, normals: list) -> float:
    """Follow-up: likelihood-ratio delta of a cash-or-nothing digital call."""
    pass
