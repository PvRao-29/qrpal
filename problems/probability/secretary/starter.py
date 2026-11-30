def success_prob(n: int, r: int) -> float:
    """P(you end up with the best of n candidates) when you reject the first r - 1, then take the first
    candidate who is better than everyone before them."""
    pass


def best_cutoff(n: int) -> list:
    """[r, probability] for the r that maximises success_prob(n, r); the smallest such r if there is a tie."""
    pass


def stopping_value(n: int) -> float:
    """Follow-up: expected value of the number you keep, playing optimally, with n Uniform(0, 1) draws."""
    pass


def thresholds(n: int) -> list:
    """Follow-up: the n acceptance thresholds, in the order the draws arrive (the last one is 0.0)."""
    pass
