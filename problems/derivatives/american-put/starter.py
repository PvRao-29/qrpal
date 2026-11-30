def american_put(S: float, K: float, T: float, r: float, q: float, sigma: float, n: int):
    """American put price on an n-step CRR tree, or None if p is not in (0, 1)."""
    pass


def exercise_boundary(S: float, K: float, T: float, r: float, q: float, sigma: float, n: int):
    """For each step 0..n-1, the largest node price where exercise is optimal (or None)."""
    pass


def early_exercise_premium(S: float, K: float, T: float, r: float, q: float, sigma: float, n: int):
    """Follow-up: American minus European price on the same tree."""
    pass
