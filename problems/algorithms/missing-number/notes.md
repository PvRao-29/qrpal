### The idea
You are not asked *where* anything is, only *which value* is absent, so order is irrelevant and a single
order-free summary of the data is enough. The sum is the simplest one: you know what it should be, and whatever is
missing from the total is the missing number.

### Derivation
The numbers \(1, \dots, n\) add up to \(n(n+1)/2\). If \(m\) is absent, the data sums to \(n(n+1)/2 - m\), so

$$m = \frac{n(n+1)}{2} - \sum_i \text{nums}_i .$$

One pass, one running total: \(O(n)\) time, \(O(1)\) space.

**Two gaps** \(a < b\). The same subtraction gives \(s = a + b\): one equation, two unknowns. Two ways to finish:

- *Split.* Since \(a \ne b\), \(a < s/2 < b\), so with \(p = \lfloor s/2 \rfloor\) exactly one gap lies in
  \(1..p\). Sum only the values \(\le p\) and apply the one-gap formula to that half:
  \(a = p(p+1)/2 - \sum_{v \le p} v\), then \(b = s - a\). Two passes, still \(O(1)\) space.
- *Second moment.* Sum the squares as well: \(q = a^2 + b^2\). Then \(ab = (s^2 - q)/2\) and \(a, b\) are the roots
  of \(x^2 - sx + ab = 0\). Use integer arithmetic (`math.isqrt`), not floats.

### Sanity checks
- \(n = 1\) with an empty list gives \(1 - 0 = 1\).
- For \(n = 300{,}000\) the total is about \(4.5 \times 10^{10}\): fine in Python, where integers never overflow,
  but past the range of a 32-bit integer. In a fixed-width language use a 64-bit total or the XOR version:
  XOR of \(1..n\) together with every element leaves exactly the missing value, and cannot overflow.
- Costs of the alternatives: a scan per candidate is \(O(n^2)\) time; sorting is \(O(n \log n)\) time; a set or a
  boolean array is \(O(n)\) time but \(O(n)\) space.

### Usual mistakes
- `for k in range(1, n + 1): if k not in nums`. It reads as one loop, but `in` on a list is itself a loop.
- Computing \(n(n+1)/2\) with float division. Above \(2^{53}\) a float cannot hold every integer.
- In the follow-up, splitting at \(n/2\) instead of at \(s/2\): both gaps can be on the same side of \(n/2\).
- Returning the two gaps in the order found instead of ascending.

### Follow-ups an interviewer asks next
- *\(k\) gaps, \(k\) small?* Keep \(k\) power sums and solve the resulting system (Newton's identities), or XOR-partition
  recursively; with \(O(k)\) extra space either works in a few passes.
- *The data arrives sorted?* Binary search for the first index \(i\) with `nums[i] != i + 1`: \(O(\log n)\).
- *One number is duplicated instead of missing?* Same trick with the sign flipped: sum minus \(n(n+1)/2\).
- *A real feed never ends. How do you detect gaps online?* Track the highest sequence number seen and a small set
  of outstanding gaps; memory is proportional to the number of open gaps, not to the stream.
