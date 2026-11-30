def forward_vols(Ts: list, vols: list) -> list:
    """Forward vol on each interval [T_{i-1}, T_i] (T_{-1} = 0), or None where the forward variance is negative."""
    pass


def interp_vol(Ts: list, vols: list, t: float):
    """Implied vol at t with total variance linear between pillars, or None."""
    pass


def forward_start_call(S: float, k: float, Ta: float, Tb: float, r: float, q: float, Ts: list, vols: list):
    """Follow-up: forward-start call struck at k S(Ta), expiring at Tb."""
    pass
