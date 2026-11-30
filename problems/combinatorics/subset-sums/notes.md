### The idea
Summing over all submasks of every mask looks like \(3^b\) work (each element is "in both", "in mask only" or "in
neither"), but the sum factorises over the bits: decide one bit at a time whether the submask may differ from the
mask there. That is a \(b\)-fold product of tiny \(2 \times 2\) transforms, applied in \(O(b\,2^b)\).

### Derivation
**One bit at a time.** Let \(h_i[\text{mask}]\) be the sum of \(f[\text{sub}]\) over sub that equal mask on bits \(i..b-1\) and are any
submask on bits \(0..i-1\). Then \(h_0 = f\), \(h_b = g\), and

$$h_{i+1}[m] = h_i[m] + [\text{bit } i \in m]\; h_i[m \setminus \{i\}].$$

In place: for each bit, for each mask containing it, `g[mask] += g[mask ^ bit]`.

**Inverse.** Each step is invertible (subtract instead of add), so the Möbius transform is the same loop with \(-\).
Written out: \(f[m] = \sum_{s \subseteq m}(-1)^{|m| - |s|}g[s]\), inclusion-exclusion over the missing elements.

**Disjoint pairs.** \(a \,\&\, b = 0\) iff \(b \subseteq \overline{a}\). With \(c[v]\) the number of items equal to \(v\), the transform gives
\(C[m]\) = number of items inside \(m\). Ordered pairs: \(\sum_i C[\overline{\text{nums}_i}]\), minus the \(i = j\) terms (only items equal
to 0), halved.

**Covering.** \(2^{C[T]} - 1\) non-empty subsets have OR inside \(T\); inclusion-exclusion over the bits not in \(T\) leaves those
whose OR is exactly full: \(\sum_T (-1)^{b - |T|}(2^{C[T]} - 1)\).

### Sanity checks
- \(f \equiv 1\): \(g[m] = 2^{|m|}\). The transform of a point mass at \(s\) is the indicator of the supersets of \(s\).
- `mobius(subset_sums(f)) == f` for every \(f\).
- All items 0: every pair is disjoint, \(\binom N2\).

### Usual mistakes
- Iterating masks in the wrong order with the bit loop inside: the in-place update then mixes bits that were not yet
  processed. Keep the bit loop outside.
- Forgetting the \(i = j\) term for the zero mask, or not halving ordered pairs.
- Enumerating submasks with `sub = (sub - 1) & mask` for every mask: correct, but \(3^{16} \approx 4.3 \times 10^7\) steps.

### Follow-ups an interviewer asks next
- *Sums over supersets?* The same loop with the roles of set and unset bits swapped.
- *Count pairs whose OR is full?* \(a \mid b = \text{full}\) iff \(\overline a \,\&\, \overline b = 0\): disjoint pairs of the complements.
- *Subset convolution \(h[m] = \sum_{s \subseteq m} f[s]g[m \setminus s]\)?* Ranked zeta transforms (by popcount), multiply pointwise,
  invert: \(O(b^2 2^b)\).
