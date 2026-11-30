def mle_bernoulli(xs: list) -> float:
    """MLE of p from 0/1 data. None for an empty list."""
    pass


def mle_exponential(xs: list) -> float:
    """MLE of the rate lambda from positive data with density lambda * exp(-lambda x). None for an empty list."""
    pass


def mle_normal(xs: list) -> list:
    """[mu_hat, sigma2_hat]: the joint MLE of a normal's mean and variance. None for an empty list."""
    pass


def normal_loglik(xs: list, mu: float, sigma: float) -> float:
    """Follow-up: log-likelihood of xs under Normal(mu, sigma^2); sigma is a standard deviation."""
    pass


def mle_uniform_width(xs: list) -> float:
    """Follow-up: MLE of theta for draws from Uniform[0, theta]. None for an empty list."""
    pass
