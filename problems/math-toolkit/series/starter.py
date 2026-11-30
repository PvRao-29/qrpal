def geometric_sum(a: float, r: float, n: int) -> float:
    """a + a r + ... + a r^(n-1): the first n terms. Must handle r = 1."""
    pass


def geometric_total(a: float, r: float) -> float:
    """Sum of a r^k over all k >= 0, or None if |r| >= 1."""
    pass


def weighted_geometric(r: float) -> float:
    """Sum of k r^k over all k >= 1, or None if |r| >= 1."""
    pass


def annuity_pv(payment: float, rate: float, n: int) -> float:
    """Follow-up: present value of n end-of-period payments at the given per-period rate."""
    pass


def perpetuity_pv(payment: float, rate: float) -> float:
    """Follow-up: present value of end-of-period payments forever, or None if rate <= 0."""
    pass
