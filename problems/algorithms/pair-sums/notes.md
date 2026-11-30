### The idea
For each value \(v\), its partner is forced: it must be \(\text{target} - v\). So the inner loop of the brute force
("scan everything for a partner") is really a question "how many times have I seen this one number?", and a hash
map answers that in \(O(1)\) expected time.

### Derivation
Sweep left to right with a dictionary `seen` mapping value to number of occurrences so far. When \(v\) arrives:

1. add `seen[target - v]` to the answer (every earlier partner forms one pair with this \(v\));
2. then record \(v\): `seen[v] += 1`.

Looking only *backwards* means each pair \((i, j)\) is counted once, at \(j\), and step 2 after step 1 means \(v\)
never pairs with itself. \(O(n)\) expected time, \(O(n)\) space.

The same count from a frequency table \(c\), in closed form:

$$\sum_{v < \text{target} - v} c_v\, c_{\text{target}-v} \;+\; \binom{c_{\text{target}/2}}{2},$$

the second term present only when target is even.

**Sorted input.** Put `i` at the left end and `j` at the right. If the sum is too small, only a larger left value
can help, so `i += 1`; if too large, `j -= 1`. On a hit with `nums[i] != nums[j]`, count the run of values equal
to `nums[i]` (length \(a\)) and the run equal to `nums[j]` (length \(b\)), add \(ab\), and skip both runs. If
`nums[i] == nums[j]`, everything between them is the same value: add \(m(m-1)/2\) for the \(m = j - i + 1\)
elements and stop. \(O(n)\) time, \(O(1)\) space.

### Sanity checks
- `[4, 4, 4, 4]` with target 8 is \(\binom{4}{2} = 6\), not \(4 \times 4 / 2 = 8\) and not 2.
- All \(n\) values equal to target/2 gives \(n(n-1)/2\): for \(n = 200{,}000\) that is about \(2 \times 10^{10}\), so
  the answer needs more than 32 bits.
- No value has a partner: the answer is 0 and the dictionary pass still costs \(O(n)\).

### Usual mistakes
- **Double counting**: adding \(c_v c_{\text{target}-v}\) for every \(v\) counts each pair from both ends.
- **Self-pairing**: when \(v = \text{target} - v\), the product \(c_v^2\) pairs every order with itself. Halving the
  total does not fix it; the right count is \(c_v(c_v - 1)/2\).
- Using a set instead of counts, which forgets duplicates.
- In the two-pointer version, moving both pointers by one after a hit: with runs of equal values that misses most
  of the pairs.
- `x in list` inside the loop: it is the quadratic scan again.

### Follow-ups an interviewer asks next
- *Why "expected" \(O(n)\)?* A hash lookup is \(O(1)\) on average; adversarial keys can degrade it. Sorting gives a
  guaranteed \(O(n \log n)\).
- *Count triples that sum to the target?* Sort, fix the first element, run two pointers on the rest: \(O(n^2)\).
- *Floats instead of integers?* Exact equality is meaningless; you need a tolerance, which breaks hashing. Sort and
  use two pointers with a band, or round to ticks first.
- *List the pairs instead of counting them?* The output alone can be \(\Theta(n^2)\), so no algorithm can be faster
  than that in the worst case.
