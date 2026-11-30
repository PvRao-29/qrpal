def bold_play_success(x: float, p: float) -> float:
    """Success probability of bold play (stake min(x, 1 - x)) from fortune x = k / 2^m, goal 1."""
    pass


def bold_play_units(k: int, n: int, p: float) -> float:
    """Follow-up: success probability of bold play from k units with a goal of n units."""
    pass


def timid_play_success(k: int, n: int, p: float) -> float:
    """Follow-up: success probability when every stake is one unit (k units, goal n)."""
    pass


def bold_beats_timid(k: int, n: int, p: float) -> bool:
    """Follow-up: True when bold play's success probability exceeds timid play's by a factor of more than 1 + 1e-9."""
    pass
