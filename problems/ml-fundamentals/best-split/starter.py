def best_split(x: list, y: list):
    """[threshold, sse] of the split of one feature that minimises the total within-side squared error
    (ties to the smallest threshold); None if x has fewer than two distinct values."""
    pass


def split_gain(x: list, y: list) -> float:
    """Follow-up: squared error about the overall mean minus the SSE of the best split; 0.0 if no split exists."""
    pass
