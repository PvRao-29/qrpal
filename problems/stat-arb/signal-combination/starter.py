def combined_ic(ics: list, corr: list) -> float:
    """The largest IC any linear combination of the signals can have; None if undefined or inconsistent."""
    pass


def combo_weights(ics: list, corr: list) -> list:
    """The weights that achieve it, scaled so the combined signal has unit variance; None if undefined."""
    pass


def equal_weight_ic(ics: list, corr: list) -> float:
    """IC of the equal-weighted sum of the signals; None if that sum has zero variance."""
    pass
