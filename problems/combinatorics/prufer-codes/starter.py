def count_trees(n: int) -> int:
    """Number of labelled trees on vertices 1..n."""
    pass


def prufer_encode(n: int, edges: list) -> list:
    """Prufer code (n - 2 labels) of the tree on 1..n with the given edges."""
    pass


def prufer_decode(code: list) -> list:
    """Edges [u, v] (u < v, sorted) of the tree on len(code) + 2 vertices with this Prufer code."""
    pass


def trees_with_degrees(degrees: list) -> int:
    """Follow-up: number of labelled trees where vertex i has degree degrees[i - 1]."""
    pass
