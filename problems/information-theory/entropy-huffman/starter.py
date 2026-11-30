def entropy_bits(counts: list) -> float:
    """Entropy in bits of the distribution p_i = counts[i] / sum(counts), with 0 log 0 = 0."""
    pass


def huffman_lengths(counts: list) -> list:
    """Codeword length of each symbol in the Huffman code built with the statement's tie rule (0 for count 0)."""
    pass


def huffman_expected_length(counts: list) -> float:
    """Expected Huffman codeword length in bits per symbol."""
    pass


def block_huffman_rate(counts: list, k: int) -> float:
    """Follow-up: expected bits per source symbol when blocks of k iid symbols are Huffman-coded."""
    pass
