---
title: Entropy and Huffman Codes
difficulty: Easy
order: 1
minutes: 15
tags: entropy, huffman coding, source coding
---
A message is written in an alphabet of \(n\) symbols, and symbol \(i\) occurred `counts[i]` times. Treat the
frequencies \(p_i = c_i / T\), with \(T = \sum_i c_i\), as the source distribution.

**Entropy.** Return \(H = -\sum_i p_i \log_2 p_i\) in **bits**, with the convention \(0 \log 0 = 0\) (symbols with
count 0 contribute nothing).

**Huffman code.** Build a binary prefix code by Huffman's algorithm, with this exact tie rule. Start with one node
per symbol with a positive count; a node has a **weight** (the total count of the symbols below it) and a **label**
(the smallest symbol index below it). Repeatedly remove the two nodes that come first in the order
\((\text{weight}, \text{label})\), smaller weight first and, on equal weights, smaller label first, and replace them
by one node whose children they are. When one node is left it is the root, and a symbol's codeword length is its
depth. Symbols with count 0 get no codeword: report length 0. If only one symbol has a positive count it needs no
bits at all: report length 0 for it too.

```
entropy_bits(counts: list) -> float
huffman_lengths(counts: list) -> list               # one int per symbol
huffman_expected_length(counts: list) -> float      # L = sum_i p_i * length_i, bits per symbol
```

### Example
```
entropy_bits([4, 2, 1, 1])             -> 1.75
huffman_lengths([4, 2, 1, 1])          -> [1, 2, 3, 3]
huffman_expected_length([4, 2, 1, 1])  -> 1.75

huffman_lengths([1, 1, 2, 2])          -> [3, 3, 2, 1]
huffman_expected_length([1, 1, 2, 2])  -> 2.0
entropy_bits([1, 1, 2, 2])             -> 1.9182958...
```
In the second example, symbols 0 and 1 merge into a node of weight 2 and label 0. Three nodes of weight 2 are left,
with labels 0, 2 and 3, and the rule merges labels 0 and 2. Another tie rule gives the lengths `[2, 2, 2, 2]`. Check
that both have the same expected length, and ask yourself why that has to be so.

Whatever the tie rule, the expected length satisfies \(H \le L < H + 1\). Find out which distributions reach \(L = H\).

### Follow-up: coding blocks
The extra bit can be spread thin. Group the message into blocks of \(k\) consecutive symbols, assume the symbols
are independent, and Huffman-code the blocks: block \((i_1, \dots, i_k)\) has weight \(c_{i_1} c_{i_2} \cdots c_{i_k}\)
(blocks of weight 0 get no codeword). Return the expected number of bits **per source symbol**, \(L_k / k\).

```
block_huffman_rate(counts: list, k: int) -> float
```
```
block_huffman_rate([9, 1], 1)  -> 1.0
block_huffman_rate([9, 1], 2)  -> 0.645        # entropy_bits([9, 1]) = 0.4690
```

### Constraints
- \(1 \le n \le 20000\); counts are integers with \(0 \le c_i \le 10^{12}\), at least one of them positive.
- Follow-up: \(n^k \le 4096\).
- Floats are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-15}\)); lengths are compared exactly.
- One test has a symbol with count \(10^{12}\) next to a symbol with count 1. Its entropy is about
  \(4 \times 10^{-11}\) bits, and \(\log p\) of a \(p\) one part in \(10^{12}\) below 1 loses most of its digits if
  you form \(p\) first. Compute the logarithm of a dominant symbol's probability from the small complement.

### What the interviewer is probing
- Can you read entropy as the average number of yes/no questions an optimal scheme needs, and say why it is a
  lower bound for any code?
- Do you know why Huffman's greedy merge is optimal, and that ties change the code but not its cost?
- Can you explain the extra bit, and how coding longer blocks removes it?
