def autocovariances(xs: list, max_lag: int) -> list:
    """[g_0, ..., g_max_lag]: biased sample autocovariances (overall mean, divisor n); None if max_lag >= n."""
    pass


def yule_walker(xs: list, p: int) -> list:
    """[phi_1, ..., phi_p] solving the Yule-Walker equations, in O(n p + p^2); None if p >= n or xs is constant."""
    pass


def pacf(xs: list, max_lag: int) -> list:
    """Follow-up: [phi_11, ..., phi_LL], the last coefficient of each order's fit; None if undefined."""
    pass
