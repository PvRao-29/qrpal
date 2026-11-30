def heston_cf(u: float, S: float, T: float, r: float, q: float, v0: float, kappa: float, theta: float,
              sigma: float, rho: float) -> list:
    """[Re, Im] of E[exp(i u ln S_T)] under Heston."""
    pass


def heston_call(S: float, K: float, T: float, r: float, q: float, v0: float, kappa: float, theta: float,
                sigma: float, rho: float) -> float:
    """Heston European call price by Fourier inversion."""
    pass


def heston_put(S: float, K: float, T: float, r: float, q: float, v0: float, kappa: float, theta: float,
               sigma: float, rho: float) -> float:
    """Follow-up: the put, by parity."""
    pass
