def spread_zscores(y: list, x: list, beta: float, window: int, include_today: bool) -> list:
    """z-score of the spread y - beta x against a trailing window; None where undefined."""
    pass


def inclusive_z(z_excluded: float, window: int) -> float:
    """Follow-up: today's z-score once today joins the window, given its score against the other window - 1 points."""
    pass


def max_abs_z(window: int) -> float:
    """Follow-up: the largest |z| possible when today is inside its own window of this length."""
    pass
