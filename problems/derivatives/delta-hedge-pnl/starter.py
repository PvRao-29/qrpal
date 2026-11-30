def hedge_pnl(path: list, K: float, T: float, r: float, sigma: float) -> float:
    """Final P&L of a short call, sold at the BS price and delta-hedged at each step of the path."""
    pass


def gamma_theta_estimate(path: list, K: float, T: float, r: float, sigma: float) -> float:
    """Sum of 0.5 Gamma_i S_i^2 (sigma^2 dt - R_i^2) e^{r (T - t_{i+1})}."""
    pass


def hedge_pnl_two_vols(path: list, K: float, T: float, r: float, sigma_price: float, sigma_hedge: float) -> float:
    """Follow-up: sell at sigma_price, hedge with deltas at sigma_hedge."""
    pass
