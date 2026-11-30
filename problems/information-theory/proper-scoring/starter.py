def expected_log_loss(p: list, q: list) -> float:
    """E[-ln q(X)] for X ~ p, in nats; None if infinite."""
    pass


def expected_brier(p: list, q: list) -> float:
    """E[sum_k (q_k - [X = k])^2] for X ~ p."""
    pass


def misreport_penalty(p: list, q: list, rule: str) -> float:
    """Expected score of reporting q minus that of reporting p, for rule "log" (nats) or "brier"; None if infinite."""
    pass


def log_loss_decomposition(forecasts: list, outcomes: list) -> list:
    """Follow-up: [log loss, reliability, resolution, uncertainty] in nats for binary forecasts; None if infinite."""
    pass
