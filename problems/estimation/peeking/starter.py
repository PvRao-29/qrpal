def peeking_type1(looks: list, c: float) -> float:
    """P(|Z_k| >= c at some look k) under the null, for cumulative sample sizes `looks`."""
    pass


def crossing_probability(looks: list, bounds: list) -> float:
    """P(|Z_k| >= bounds[k] at some look k) under the null."""
    pass


def pocock_constant(K: int, alpha: float) -> float:
    """The constant boundary c for K equally spaced looks with overall Type I error alpha."""
    pass


def obrien_fleming_constant(K: int, alpha: float) -> float:
    """Follow-up: the C in the boundaries C sqrt(K / k), k = 1..K, with overall Type I error alpha."""
    pass
