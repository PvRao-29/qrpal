from typing import Optional


def prob_shared(n: int, d: int) -> float:
    """P(at least two of n people share a birthday) with d equally likely days."""
    pass


def min_people(d: int, q: float) -> int:
    """Smallest n for which prob_shared(n, d) >= q."""
    pass


def prob_birthmate(n: int, d: int) -> float:
    """Follow-up: P(at least one of n other people has YOUR birthday)."""
    pass


def min_people_birthmate(d: int, q: float) -> Optional[int]:
    """Follow-up: smallest n for which prob_birthmate(n, d) >= q, or None if no n is enough."""
    pass
