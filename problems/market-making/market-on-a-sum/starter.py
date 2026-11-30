def sum_stats(n: int, sides: int) -> list:
    """[mean, sd] of the total of n fair dice with faces 1..sides."""
    pass


def quote(n: int, sides: int, z: float) -> list:
    """[mean - z * sd, mean + z * sd] for the same total."""
    pass


def random_sum_stats(mean_n: float, var_n: float, mean_x: float, var_x: float) -> list:
    """Follow-up 1: [mean, VARIANCE] of X_1 + ... + X_N when the count N is random and independent of the X's."""
    pass


def fair_value(deck: list, known: list, n_unknown: int) -> list:
    """Follow-up 2: [mean, sd] of sum(known) plus n_unknown cards dealt without replacement from the unseen cards."""
    pass
