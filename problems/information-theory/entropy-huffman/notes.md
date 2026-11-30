### The idea
Entropy is the average of \(-\log_2 p(X)\), the number of bits an ideal code spends on outcome \(X\). Real codewords
have whole-bit lengths, so a code can only approximate \(-\log_2 p_i\). Huffman's greedy merge finds the best whole-bit
code, and its cost sits within one bit of the entropy; coding blocks divides that one bit by the block length.

### Derivation
**Lower bound.** A prefix code has \(\sum_i 2^{-\ell_i} \le 1\) (Kraft). Let \(q_i = 2^{-\ell_i} / \sum_j 2^{-\ell_j}\).
Then \(L - H = \sum_i p_i \ell_i + \sum_i p_i \log_2 p_i = D(p\,\|\,q) - \log_2 \sum_j 2^{-\ell_j} \ge 0\), with equality
iff \(p_i = 2^{-\ell_i}\): every probability a power of 1/2 (dyadic), as in `[4, 2, 1, 1]`.

**Upper bound.** The lengths \(\ell_i = \lceil -\log_2 p_i \rceil\) satisfy Kraft, so a prefix code with them exists,
and \(\ell_i < -\log_2 p_i + 1\) gives \(L < H + 1\). Huffman is optimal, so it does at least as well.

**Why Huffman is optimal.** In some optimal code the two least likely symbols are siblings at the deepest level.
Merging them into one symbol of their total probability reduces the problem by one symbol, and the cost changes by
exactly that total probability in both the small and the big problem.

**Expected length without the tree.** Every merge puts one more bit on each symbol below it, so
\(T \cdot L = \sum (\text{weights of all merged nodes})\). Every optimal code has the same \(L\), so ties cannot change it.

**Blocks.** For \(k\) iid symbols, the block entropy is \(kH\), so \(kH \le L_k < kH + 1\) and \(H \le L_k / k < H + 1/k\).

**Numerics.** For \(p\) near 1, \(-p \log p \approx 1 - p\) is tiny but \(\log p\) of a rounded \(p\) carries an absolute
error of about \(10^{-16}\). Use \(\log p = \operatorname{log1p}(-(T - c)/T)\), with \(T - c\) exact.

### Sanity checks
- Uniform on \(2^m\) symbols: \(H = L = m\). Uniform on 3: \(H = \log_2 3 = 1.585\), \(L = 5/3\).
- A 0.9/0.1 coin: \(H = 0.469\) bits but any code needs 1 bit per symbol; pairs give 0.645, blocks of four 0.4926.
- Fibonacci counts give the most lopsided tree, lengths \(1, 2, \dots, n-1, n-1\).

### Usual mistakes
- Logs in the wrong base: nats are \(\ln 2 \approx 0.693\) times bits.
- Giving a lone symbol a 1-bit codeword. That is what a practical encoder does, but it breaks \(L < H + 1\) for
  \(H = 0\); here nothing needs to be sent.
- Breaking ties by insertion order or by the heap's whim and expecting the lengths to match another code.
- Thinking the Huffman lengths are \(\lceil -\log_2 p_i \rceil\): they are often shorter, and sometimes a symbol gets a
  codeword longer than \(\lceil -\log_2 p_i \rceil\).

### Follow-ups an interviewer asks next
- *How do you beat the extra bit without exponential block tables?* Arithmetic coding gets within about 2 bits of
  \(-\log_2 p(\text{message})\) for the whole message.
- *What if the code is built for \(q\) but the source is \(p\)?* The cost rises by \(D(p\,\|\,q)\) bits per symbol.
- *Twenty questions?* Huffman is the optimal question tree: its expected number of yes/no questions is \(L\).
- *What does this have to do with trading?* \(-\log_2 p\) is surprise; models that compress returns well are
  models that predict them, and the extra cost of a wrong model is the same KL divergence that reappears in
  Kelly betting.
