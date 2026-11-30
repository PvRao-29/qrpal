---
title: Colouring a Cube
difficulty: Medium
order: 12
minutes: 25
tags: polya enumeration, burnside's lemma, group actions
---
Each face of a cube is painted with one of \(k\) colours (not every colour has to be used). Two paintings are the same
if a **rotation** of the cube in space carries one onto the other (no reflections: you cannot turn a cube inside
out). Return the number of distinct paintings.

```
cube_faces(k: int) -> int
```

The same question for a square \(n \times n\) board whose cells are coloured: count colourings up to the four
rotations of the board, and up to all eight symmetries of the square (rotations and reflections in the two
midlines and the two diagonals).

```
grid_rotations(n: int, k: int) -> int
grid_symmetries(n: int, k: int) -> int
```

### Example
```
cube_faces(2)            -> 10
cube_faces(3)            -> 57
grid_rotations(2, 2)     -> 6
grid_rotations(3, 2)     -> 140
grid_symmetries(3, 2)    -> 102
```

### Follow-up: a fixed number of faces of each colour
Return the number of distinct cubes (up to rotation) with exactly `counts[i]` faces of colour \(i\).

```
cube_faces_counts(counts: list) -> int
```

```
cube_faces_counts([3, 3])              -> 2      # the three faces of one colour meet at a corner, or wrap a band
cube_faces_counts([2, 2, 2])           -> 6
cube_faces_counts([1, 1, 1, 1, 1, 1])  -> 30     # 720 colourings, none fixed by a rotation but the identity
```

### Constraints
- `cube_faces`: \(1 \le k \le 10^9\).
- `grid_*`: \(1 \le n \le 60\), \(1 \le k \le 10^6\), with \(k^{n^2}\) at most 4,000 digits.
- `cube_faces_counts`: 1 to 6 entries, each \(\ge 0\); return 0 unless they add up to 6.
- Exact integers.

### What the interviewer is probing
- Do you know the rotation group of the cube (24 elements) well enough to list its elements by type and count
  each type's cycles on the faces?
- Can you turn "colourings fixed by a symmetry" into "colour each cycle with one colour", and get the cycle counts
  of a square's rotations and reflections right for both odd and even \(n\)?
- For the follow-up: when the colour counts are fixed, which rotations can fix anything, and in how many ways?
