def classify(events: list) -> list:
    """One "B" or "S" per trade on the tape, in order: quote rule first, tick rule for trades at the mid."""
    pass


def signed_volume(events: list) -> float:
    """Follow-up: total size of the buys minus total size of the sells. Trades are ["T", price, size]."""
    pass


def flow_imbalance(events: list) -> float:
    """Follow-up: signed volume divided by total volume, between -1 and 1. None if nothing traded."""
    pass
