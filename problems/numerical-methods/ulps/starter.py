import struct


def next_up(x: float) -> float:
    """The smallest double strictly greater than x. No math.nextafter."""
    pass


def ulp(x: float) -> float:
    """next_up(|x|) - |x|. No math.ulp."""
    pass


def ulp_distance(a: float, b: float) -> int:
    """How many doubles apart a and b are; 0.0 and -0.0 count as the same number."""
    pass


def round_up_div(p: int, q: int) -> float:
    """Follow-up: the smallest double >= p/q exactly."""
    pass
