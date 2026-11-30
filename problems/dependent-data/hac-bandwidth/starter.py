def hac_lrv(u: list, kernel_name: str, bandwidth: float) -> float:
    """Kernel estimate g_0 + 2 sum_j k(j / bandwidth) g_j of the long-run variance of u."""
    pass


def andrews_bandwidth(u: list, kernel_name: str) -> float:
    """Andrews' AR(1) plug-in bandwidth for 'bartlett', 'parzen' or 'qs'; None if undefined."""
    pass


def hac_auto_se(u: list, kernel_name: str) -> float:
    """Follow-up: standard error of the mean of u with the kernel at its Andrews bandwidth; None if undefined."""
    pass
