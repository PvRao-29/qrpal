def binomial_pmf(n: int, k: int, p: float) -> float:
    """P(exactly k successes in n independent trials with success probability p). 0.0 if k > n."""
    pass


def poisson_pmf(lam: float, k: int) -> float:
    """P(exactly k events) for a Poisson count with mean lam."""
    pass


def geometric_pmf(p: float, k: int) -> float:
    """P(the first success comes on trial k), k = 1, 2, ..."""
    pass


def exponential_survival(lam: float, t: float) -> float:
    """P(X > t) for an exponential waiting time with rate lam."""
    pass


def poisson_approx_error(n: int, p: float, k: int) -> float:
    """Follow-up: binomial pmf at k minus the Poisson pmf at k with lam = n * p."""
    pass


def exp_conditional_survival(lam: float, s: float, t: float) -> float:
    """Follow-up: P(X > s + t | X > s) for an exponential waiting time with rate lam."""
    pass
