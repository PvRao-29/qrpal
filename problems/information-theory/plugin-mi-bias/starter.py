def expected_plugin_entropy(p: list, n: int) -> float:
    """Exact E[plug-in entropy] (nats) of n iid draws from p (weights, normalised by their sum)."""
    pass


def miller_madow(counts: list) -> float:
    """Miller-Madow entropy estimate (nats) from observed counts."""
    pass


def expected_plugin_mi(joint: list, n: int) -> float:
    """Exact E[plug-in mutual information] (nats) of n iid pairs drawn from joint (weights)."""
    pass


def expected_mm_entropy(p: list, n: int) -> float:
    """Follow-up: exact E[Miller-Madow estimate] (nats) for n iid draws from p."""
    pass


def mm_mutual_information(table: list) -> float:
    """Follow-up: Miller-Madow corrected mutual information (nats) from a contingency table of counts."""
    pass
