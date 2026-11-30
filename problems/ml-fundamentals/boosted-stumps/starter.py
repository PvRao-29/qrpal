def boost_predict(x: list, y: list, rounds: int, learning_rate: float, x_new: list) -> list:
    """Predictions at x_new of a boosted-stump model: start from mean(y), then `rounds` times fit the best-split
    stump to the residuals and add learning_rate times it. A point on a threshold goes right."""
    pass


def training_mse_path(x: list, y: list, rounds: int, learning_rate: float) -> list:
    """Follow-up: training MSE after 0, 1, ..., rounds rounds (rounds + 1 numbers)."""
    pass
