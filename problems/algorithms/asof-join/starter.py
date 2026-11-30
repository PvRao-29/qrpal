def asof_join(trade_times: list, quote_times: list, quote_values: list) -> list:
    """For each trade, the value of the latest quote at or before it (None if there is no quote yet)."""
    pass


def asof_join_tolerance(trade_times: list, quote_times: list, quote_values: list, max_age: int) -> list:
    """Follow-up: the same, but None when that quote is more than max_age old."""
    pass
