import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-15}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(3501)
    t = [
        fn("Four equally likely symbols", "entropy_bits", [1, 1, 1, 1], expected=2.0, **T),
        fn("Dyadic probabilities 1/2, 1/4, 1/8, 1/8", "entropy_bits", [4, 2, 1, 1], expected=1.75, **T),
        fn("Three equally likely symbols", "entropy_bits", [5, 5, 5], expected=math.log2(3), **T),
        fn("Biased coin 0.9 / 0.1", "entropy_bits", [9, 1], **T),
        fn("Only one symbol ever occurs", "entropy_bits", [0, 5, 0], expected=0.0, **T),
        # H is about 4.1e-11 bits: log(p) of a p just below 1 must not be taken naively
        fn("One symbol is almost certain", "entropy_bits", [10**12, 1], **T),
        fn("Dyadic code lengths", "huffman_lengths", [4, 2, 1, 1], expected=[1, 2, 3, 3]),
        # merge 1+1 -> (2, label 0); then (2, 0) and (2, 2) tie with (2, 3) and win on label (worked by hand)
        fn("Ties decided by the rule", "huffman_lengths", [1, 1, 2, 2], expected=[3, 3, 2, 1]),
        fn("Fibonacci counts give the deepest tree", "huffman_lengths", [1, 1, 2, 3, 5, 8, 13],
           expected=[6, 6, 5, 4, 3, 2, 1]),
        fn("Zero counts get no codeword", "huffman_lengths", [7, 0, 3], expected=[1, 0, 1]),
        fn("A single symbol needs no bits", "huffman_lengths", [0, 5, 0], expected=[0, 0, 0]),
        fn("Expected length, uniform on four", "huffman_expected_length", [1, 1, 1, 1], expected=2.0, **T),
        fn("Expected length, uniform on three", "huffman_expected_length", [1, 1, 1], expected=5 / 3, **T),
        fn("Expected length of a 0.9 / 0.1 coin", "huffman_expected_length", [9, 1], expected=1.0, **T),
        fn("Expected length with ties", "huffman_expected_length", [1, 1, 2, 2], expected=2.0, **T),
    ]
    zipf = [int(10**6 / (i + 1)) for i in range(400)]
    t += [
        fn("Many symbols: 20000 random counts", "entropy_bits", [rng.randint(0, 1000) for _ in range(20000)],
           hidden=True, **T),
        fn("A dominant symbol among several", "entropy_bits", [3, 10**12, 7, 0, 1, 10**4], hidden=True, **T),
        fn("Zipf counts", "entropy_bits", zipf, hidden=True, **T),
        fn("Lengths with many ties", "huffman_lengths", [rng.randint(1, 4) for _ in range(300)], hidden=True),
        fn("Lengths for 1500 random counts", "huffman_lengths", [rng.randint(0, 10**6) for _ in range(1500)],
           hidden=True),
        fn("Lengths for Zipf counts", "huffman_lengths", zipf, hidden=True),
        fn("Expected length, 20000 random counts", "huffman_expected_length",
           [rng.randint(1, 10**9) for _ in range(20000)], hidden=True, **T),
        fn("Expected length, a dominant symbol", "huffman_expected_length", [10**12, 1, 1, 2], hidden=True, **T),
        fn("Expected length, Zipf counts", "huffman_expected_length", zipf, hidden=True, **T),
    ]
    t += [
        fn("Follow-up: blocks of one", "block_huffman_rate", [9, 1], 1, expected=1.0, **F, **T),
        # blocks 81, 9, 9, 1: merges cost 10 + 19 + 100 = 129 bits per 100 blocks of two symbols
        fn("Follow-up: pairs of a 0.9 / 0.1 coin", "block_huffman_rate", [9, 1], 2, expected=0.645, **F, **T),
        # nine equal blocks: seven words of 3 bits and two of 4, 29/9 bits per pair
        fn("Follow-up: pairs of a fair three-sided die", "block_huffman_rate", [1, 1, 1], 2, expected=29 / 18,
           **F, **T),
        fn("Follow-up: blocks of four coin flips", "block_huffman_rate", [9, 1], 4, **F, **T),
        fn("Follow-up: random source, k = 3", "block_huffman_rate", [rng.randint(1, 50) for _ in range(5)], 3,
           hidden=True, **F, **T),
        fn("Follow-up: skewed source, k = 6", "block_huffman_rate", [97, 2, 1], 6, hidden=True, **F, **T),
        fn("Follow-up: a zero count, k = 4", "block_huffman_rate", [5, 0, 3, 1], 4, hidden=True, **F, **T),
    ]
    return t
