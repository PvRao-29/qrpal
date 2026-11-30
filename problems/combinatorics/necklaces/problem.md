---
title: Necklaces and Bracelets
difficulty: Medium
order: 8
minutes: 20
tags: burnside's lemma, group actions, necklaces
---
Beads are placed at the \(n\) equally spaced positions of a circle and each gets one of \(k\) colours (not every colour
has to be used). Two colourings are the same **necklace** if one is a rotation of the other, and the same
**bracelet** if one can be turned into the other by a rotation or by flipping the circle over (a reflection).
Return the number of distinct necklaces and of distinct bracelets.

```
necklaces(n: int, k: int) -> int
bracelets(n: int, k: int) -> int
```

### Example
```
necklaces(4, 2)  -> 6       # 0000, 0001, 0011, 0101, 0111, 1111
bracelets(4, 2)  -> 6
necklaces(6, 2)  -> 14
bracelets(6, 2)  -> 13      # 001011 and 001101 are mirror images: one bracelet, two necklaces
necklaces(3, 3)  -> 11
bracelets(3, 3)  -> 10
```

### Follow-up: a fixed number of beads of each colour
Return the number of necklaces (rotations only) that use exactly `counts[i]` beads of colour \(i\), so
\(n =\) `sum(counts)`.

```
necklaces_with_counts(counts: list) -> int
```

```
necklaces_with_counts([2, 2])     -> 2      # AABB and ABAB
necklaces_with_counts([3, 3])     -> 4
necklaces_with_counts([1, 5])     -> 1
```

### Constraints
- \(1 \le n \le 2000\), \(1 \le k \le 1000\), and \(k^n\) has at most 4,000 digits. The answers are exact integers.
- `counts`: 1 to 10 entries, each \(\ge 0\), with \(1 \le\) `sum(counts)` \(\le 2000\). A zero count is a colour that is not used.
- Listing the \(k^n\) colourings and grouping them is hopeless beyond tiny cases.

### What the interviewer is probing
- Do you know why "divide by the number of symmetries" is wrong (colourings with symmetry have smaller orbits) and
  what to average instead?
- Can you count the colourings fixed by a rotation through its cycle structure, and group the rotations by
  \(\gcd(n, r)\)?
- Do you get the reflections right for even and odd \(n\) (through beads, or through gaps between them)?
