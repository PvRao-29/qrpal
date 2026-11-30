def risk_contributions(weights: list, cov: list) -> dict:
    """{"vol", "marginal", "component", "percent"} for the portfolio, or None if it has no risk."""
    pass


def incremental_risk(weights: list, cov: list) -> list:
    """Follow-up: vol(w) - vol(w with w_i set to 0), for each asset i."""
    pass
