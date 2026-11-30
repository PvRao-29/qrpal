---
title: Dot, Norm, Angle
difficulty: Easy
order: 1
minutes: 10
tags: vectors, dot product, projection
refs: Kolter & Do, Linear Algebra Review, §2.1 (vector-vector products), §3.5 (norms), §3.9 (projection onto a line); Zhou, ch. 3.6 (Vectors)
---
A vector is a list of \(n\) numbers: one day's returns on \(n\) assets, or one asset's returns on \(n\) days.
Almost all of the geometry you will use comes from three quantities.

- The **dot product** \(u \cdot v = \sum_i u_i v_i\).
- The **norm** (length) \(\lVert u \rVert = \sqrt{u \cdot u}\).
- The **cosine of the angle** between \(u\) and \(v\), which you get by combining the first two.

```
dot(u: list, v: list) -> float
norm(u: list) -> float
cosine(u: list, v: list) -> float     # None if u or v is the zero vector
```

### Example
```
dot([1, 2, 3], [4, 5, 6])   -> 32
norm([3, 4])                -> 5.0
cosine([1, 0], [1, 1])      -> 0.707107      # 45 degrees
cosine([1, 2], [-2, 1])     -> 0.0           # perpendicular
cosine([1, 2], [-2, -4])    -> -1.0          # opposite directions
cosine([1, 2], [0, 0])      -> None          # the zero vector has no direction
```

### Follow-up: the shadow of one vector on another
Take a non-zero vector \(a\). The multiples \(c\,a\) form a line through the origin. Find the point of that line
closest to \(y\) (the **projection** of \(y\) onto \(a\)), and what is left of \(y\) after you take it away.

```
project_onto(y: list, a: list) -> list        # the closest point c*a; None if a is the zero vector
orthogonal_part(y: list, a: list) -> list     # y minus that point; None if a is the zero vector
```

```
project_onto([3, 1], [2, 2])            -> [2.0, 2.0]           # c = 8 / 8 = 1
project_onto([1, 2, 6], [1, 1, 1])      -> [3.0, 3.0, 3.0]       # the mean of y in every slot
orthogonal_part([1, 2, 6], [1, 1, 1])   -> [-2.0, -1.0, 3.0]     # y with its mean removed
```

### Constraints and conventions
- \(1 \le n \le 50\). In every call the two vectors have the same length. Entries are integers or short
  decimals with absolute value at most 100.
- A zero vector has every entry exactly 0 (the tests contain no "nearly zero" vectors).
- Numbers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) near zero), so a cosine of
  1.0000000000000002 for two parallel vectors is fine. Integers or floats are both accepted.

### What the interviewer is probing
- Do you know that \(u \cdot v\) is "length times length times cosine", so that its sign alone tells you whether
  two vectors point the same way?
- Can you derive the projection coefficient, either by minimising a quadratic in one variable or from "what is
  left over must be perpendicular to \(a\)"?
- Do you recognise demeaning a series as removing its projection onto the vector of ones, and a correlation as
  the cosine between two demeaned series?
