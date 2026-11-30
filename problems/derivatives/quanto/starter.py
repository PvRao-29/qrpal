def quanto_forward(S: float, T: float, r_f: float, q: float, sigma_s: float, sigma_x: float, rho: float) -> float:
    """Domestic risk-neutral expectation of the foreign stock price S_T."""
    pass


def quanto_call(S: float, K: float, T: float, r_d: float, r_f: float, q: float, sigma_s: float, sigma_x: float,
                rho: float) -> float:
    """Domestic price of a claim paying max(S_T - K, 0) domestic units at T."""
    pass


def compo_call(S: float, X: float, K: float, T: float, r_d: float, r_f: float, q: float, sigma_s: float,
               sigma_x: float, rho: float) -> float:
    """Follow-up: call on the domestic value S_T X_T struck at K domestic."""
    pass
