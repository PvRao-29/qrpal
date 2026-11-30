### The idea
You cannot pick a uniform sample from a stream of unknown length in advance, but you can keep the invariant
"after \(t\) items, the slots hold a uniform sample of those \(t\)" true at every step. Item \(t+1\) must then be
in the sample with probability \(k/(t+1)\), and it must push out a uniformly chosen current member. Drawing
\(j\) uniformly from \(0..i\) and acting only if \(j < k\) does both at once.

### Derivation
Item \(i \ge k\) draws \(j\) uniform on \(\{0, \dots, i\}\), so it enters with probability \(k/(i+1)\), and it lands
on one particular slot with probability \(1/(i+1)\).

**Inclusion.** Item \(i\) is in the sample at the end if it gets in and is never evicted. A later item \(t\) evicts
it with probability \(1/(t+1)\), so it survives step \(t\) with probability \(t/(t+1)\). For \(i \ge k\):

$$P = \frac{k}{i+1} \cdot \frac{i+1}{i+2} \cdot \frac{i+2}{i+3} \cdots \frac{n-1}{n} = \frac{k}{n}.$$

For \(i < k\) the item starts in a slot and must survive steps \(k, \dots, n-1\):

$$P = \frac{k}{k+1} \cdot \frac{k+1}{k+2} \cdots \frac{n-1}{n} = \frac{k}{n}.$$

The same for every item, and equal to 1 when \(n \le k\). (More is true: every \(k\)-subset is equally likely.)

**Writes.** Let \(X_i\) indicate that item \(i \ge k\) lands in a slot; \(E[X_i] = k/(i+1)\). By linearity

$$E[\text{replacements}] = \sum_{i=k}^{n-1} \frac{k}{i+1} = k\,(H_n - H_k) \approx k \ln\frac{n}{k},$$

where \(H_m = 1 + \tfrac12 + \dots + \tfrac1m\).

### Sanity checks
- \(k = 1\), \(n = 2\): the second item replaces the first with probability \(1/2\). Fair.
- \(k = 1\), \(n = 4\): \(\tfrac12 + \tfrac13 + \tfrac14 = \tfrac{13}{12}\) expected replacements.
- \(k = 10\), \(n = 10^6\): about \(10 \ln(10^5) \approx 115\) writes for a million items. Almost every item is
  looked at and dropped, which is why skip-ahead variants that jump straight to the next accepted item exist.

### Usual mistakes
- Accepting with a constant probability: late items are then over-represented.
- Accepting when \(u < k/(i+1)\) and then choosing the slot as `int(u * k)` from the *same* uniform. Given
  acceptance, \(u\) is uniform on \([0, k/(i+1))\), so that index is squeezed towards slot 0 (it is always 0 once
  \(i + 1 > k^2\)). One draw of `int(u * (i + 1))` makes both decisions correctly.
- An off-by-one in the range: item \(i\) is the \((i+1)\)-th item and draws from \(i + 1\) values.
- Returning \(k \ln(n/k)\) for the expected writes: it is an approximation (about 2% high for \(k = 10\),
  \(n = 100\), and worse for smaller streams).

### Follow-ups an interviewer asks next
- *Weighted sampling (probability proportional to trade size)?* Give each item the key \(u^{1/w}\) and keep the
  \(k\) largest keys with a min-heap (Efraimidis-Spirakis).
- *Sampling from a sliding window of the stream?* Harder: an evicted sample must be replaced. Keep a small
  backlog of candidates (chain or priority sampling).
- *Merging samples from two machines?* Take from each reservoir in proportion to the stream lengths
  (hypergeometric split), not half and half.
- *Why not sample every \(n/k\)-th trade?* You do not know \(n\), and periodic sampling aliases with periodic
  structure in the data, such as auctions on the minute.
