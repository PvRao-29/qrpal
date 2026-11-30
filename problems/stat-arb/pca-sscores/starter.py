def pca_residuals(returns: list, k: int) -> list:
    """T x N residual returns after regressing each stock on the top-k PCA eigenportfolios (with an intercept)."""
    pass


def s_scores(returns: list, k: int) -> list:
    """Follow-up: one s-score per stock from an OU fit of its cumulative residual; None where undefined."""
    pass
