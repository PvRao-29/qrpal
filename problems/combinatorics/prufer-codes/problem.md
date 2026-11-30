---
title: Labelled Trees and Their Codes
difficulty: Medium
order: 16
minutes: 25
tags: cayley's formula, prufer codes, bijections
---
A **labelled tree** on vertices \(1, \dots, n\) is a connected graph with \(n - 1\) edges (no cycles). Two trees are different
if their edge sets differ. How many are there? The cleanest proof is a code that writes every tree as a short
sequence of labels, one to one.

**The code.** While more than two vertices remain, find the leaf (vertex of degree 1) with the smallest label,
write down the label of its only neighbour, and delete the leaf. The \(n - 2\) labels written down, in order, are the
tree's code.

```
count_trees(n: int) -> int                 # number of labelled trees on n vertices
prufer_encode(n: int, edges: list) -> list # the code of the tree with these edges
prufer_decode(code: list) -> list          # the tree (on len(code) + 2 vertices) with this code
```

`edges` is a list of `[u, v]` pairs in any order. `prufer_decode` returns the edges as `[u, v]` with \(u < v\), sorted.

### Example
```
count_trees(4)                              -> 16
prufer_encode(4, [[1, 2], [1, 3], [1, 4]])  -> [1, 1]      # the star at 1
prufer_encode(4, [[3, 4], [2, 3], [1, 2]])  -> [2, 3]      # the path 1-2-3-4
prufer_decode([2, 3])                       -> [[1, 2], [2, 3], [3, 4]]
prufer_decode([])                           -> [[1, 2]]
```

### Follow-up: prescribed degrees
Return the number of labelled trees in which vertex \(i\) (1-indexed) has degree `degrees[i - 1]`.

```
trees_with_degrees(degrees: list) -> int
```

```
trees_with_degrees([3, 1, 1, 1])   -> 1      # the star at 1
trees_with_degrees([2, 2, 1, 1])   -> 2      # paths 3-1-2-4 and 4-1-2-3
trees_with_degrees([2, 2, 2, 2])   -> 0      # degrees of a tree add up to 2(n - 1)
```

### Constraints
- `count_trees`: \(1 \le n \le 1000\) (one vertex: one tree; exact integer).
- `prufer_encode`, `prufer_decode`: \(2 \le n \le 10^5\); the input is always a valid tree (or a code with labels in
  \(1..n\)). Searching for the smallest leaf from scratch each time is \(O(n^2)\): too slow at \(10^5\).
- `trees_with_degrees`: \(1 \le n \le 500\), degrees are integers (possibly 0 or invalid: return 0 when no tree fits).
  A single vertex has degree 0.

### What the interviewer is probing
- Can you explain why the code determines the tree (what does the code tell you about leaves?), which proves
  Cayley's formula \(n^{n-2}\)?
- Can you implement both directions in linear or \(n \log n\) time?
- For the follow-up: how many times does a vertex of degree \(d\) appear in the code, and what does that turn the
  count into?
