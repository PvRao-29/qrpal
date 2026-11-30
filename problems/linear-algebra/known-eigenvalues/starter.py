def eigs_2x2(a: float, b: float, d: float) -> list:
    """Eigenvalues of the symmetric matrix [[a, b], [b, d]], largest first."""
    pass


def eigs_rank_one(v: list) -> list:
    """All n eigenvalues of the n x n matrix v v', largest first."""
    pass


def eigs_equicorrelation(n: int, rho: float) -> list:
    """All n eigenvalues of the n x n matrix with 1 on the diagonal and rho everywhere else, largest first."""
    pass


def min_equicorrelation(n: int) -> float:
    """Follow-up: the smallest common pairwise correlation that n random variables can have."""
    pass


def eigs_inverse_and_shift(eigs: list, c: float) -> list:
    """Follow-up: given the eigenvalues of an invertible A, the eigenvalues of A^-1 + c*I, largest first."""
    pass
