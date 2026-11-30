def book_greeks(S: float, r: float, q: float, sigma: float, book: list) -> dict:
    """{"value", "delta", "gamma", "vega"} of a list of [kind, K, T, qty] positions."""
    pass


def neutralize(S: float, r: float, q: float, sigma: float, book: list, hedge1: list, hedge2: list):
    """[n1, n2, shares] making gamma, vega and delta zero, or None if the hedges cannot separate gamma and vega."""
    pass


def gamma_hedge(S: float, r: float, q: float, sigma: float, book: list, hedge: list) -> list:
    """Follow-up: [n, shares] making gamma and delta zero."""
    pass
