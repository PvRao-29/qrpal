def predict(mx: float, sx: float, my: float, sy: float, rho: float, x: float) -> float:
    """Least-squares prediction of Y at X = x, from the means, standard deviations and correlation."""
    pass


def expected_z(rho: float, z: float) -> float:
    """Follow-up: predicted z-score of Y when X is z standard deviations from its mean."""
    pass


def prob_y_above_mean(rho: float, z: float) -> float:
    """Follow-up: P(Y > my | X = mx + z * sx) for bivariate normal (X, Y); None if |rho| = 1 and z = 0."""
    pass
