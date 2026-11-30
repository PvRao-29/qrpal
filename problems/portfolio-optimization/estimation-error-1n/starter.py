def plugin_utility(mu: list, cov: list, gamma: float, n_obs: int) -> float:
    """Expected true utility of the plug-in mean-variance position built from n_obs sample periods, or None."""
    pass


def equal_weight_utility(mu: list, cov: list, gamma: float) -> float:
    """Utility of the optimally scaled equal-weighted portfolio, or None."""
    pass


def breakeven_obs(mu: list, cov: list) -> int:
    """Smallest number of periods for which the plug-in beats 1/N in expected utility, or None."""
    pass


def shrunk_plugin(mu: list, cov: list, gamma: float, n_obs: int) -> list:
    """Follow-up: [best scaling factor k, expected utility of k times the plug-in position], or None."""
    pass
