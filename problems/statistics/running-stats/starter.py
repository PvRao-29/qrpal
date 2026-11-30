class RunningStats:
    """Mean and sample variance of a changing collection of numbers, O(1) per operation."""

    def __init__(self):
        pass

    def add(self, x: float) -> None:
        """Add one value."""
        pass

    def remove(self, x: float) -> None:
        """Remove one occurrence of a value that was added earlier."""
        pass

    def mean(self):
        """Mean of the current values, or None if there are none."""
        pass

    def variance(self):
        """Sample variance (divide by n - 1) of the current values, or None if there are fewer than two."""
        pass
