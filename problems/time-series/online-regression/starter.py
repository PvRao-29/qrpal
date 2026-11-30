class OnlineRegression:
    """Exponentially weighted regression of y on x through the origin, O(1) per call."""

    def __init__(self, weight: float):
        pass

    def update(self, x: float, y: float) -> None:
        """Fold one (x, y) pair into the three moments; the first pair initialises them."""
        pass

    def beta(self) -> float:
        """Slope of the weighted no-intercept fit; None before any data or if var_x is 0."""
        pass

    def corr(self) -> float:
        """Follow-up: zero-mean correlation of x and y; None before any data or if either variance is 0."""
        pass

    def residual_var(self) -> float:
        """Follow-up: weighted mean squared residual of the fit; None whenever corr() is None."""
        pass
