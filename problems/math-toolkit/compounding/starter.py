def effective_rate(apr: float, m: int) -> float:
    """Growth over one year (as a fraction) when a quoted annual rate is compounded m times a year."""
    pass


def continuous_rate(apr: float) -> float:
    """The limit of effective_rate(apr, m) as m grows without bound."""
    pass


def doubling_time(rate: float) -> float:
    """Years for money to double under continuous compounding at `rate`; None if rate <= 0."""
    pass


def log_return(simple: float) -> float:
    """Follow-up: the log return equivalent to a simple return."""
    pass


def total_simple_return(returns: list) -> float:
    """Follow-up: the single simple return equal to earning each simple return in the list in turn."""
    pass


def up_then_down(x: float) -> float:
    """Follow-up: net simple return after a gain of x followed by a loss of x."""
    pass
