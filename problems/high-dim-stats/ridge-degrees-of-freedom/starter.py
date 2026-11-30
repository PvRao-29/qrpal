def ridge_df(singular_values: list, lam: float) -> float:
    """Effective degrees of freedom trace(H) of ridge with penalty lam, given the singular values of X."""
    pass


def ridge_lambda_for_df(singular_values: list, target: float) -> float:
    """The lam >= 0 at which ridge has `target` degrees of freedom, or None if there is none."""
    pass


def ridge_lambda_for_df_design(X: list, target: float) -> float:
    """Follow-up: the same, starting from the design matrix X (n rows, p columns)."""
    pass
