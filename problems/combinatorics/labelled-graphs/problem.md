---
title: Connected Labelled Graphs
difficulty: Hard
order: 25
minutes: 45
tags: labelled graphs, exponential generating functions, cayley's formula
---
A **labelled graph** on vertices \(1, \dots, n\) is any set of edges between distinct vertices: there are \(2^{\binom n2}\) of them.
Counting the **connected** ones directly is hard; counting all of them is trivial. The bridge is that every graph
splits uniquely into connected components, each living on its own set of labels.

```
connected_graphs(n: int) -> int                    # connected labelled graphs on n vertices
graphs_with_components(n: int, k: int) -> int      # labelled graphs with exactly k connected components
labelled_forests(n: int) -> int                    # labelled graphs with no cycle (forests)
```

### Example
```
connected_graphs(3)            -> 4        # the triangle and three paths
connected_graphs(4)            -> 38
graphs_with_components(4, 2)   -> 19
graphs_with_components(4, 4)   -> 1        # no edges
labelled_forests(4)            -> 38       # by number of edges: 16 + 15 + 6 + 1
```

The 16 three-edge forests are the spanning trees; the 15 two-edge ones are 12 paths on three vertices plus
an isolated vertex and 3 pairs of disjoint edges.

### Follow-up: is a random graph connected?
Each of the \(\binom n2\) possible edges is present independently with probability \(p\) (the Erdős–Rényi graph
\(G(n, p)\)). Return the probability that the graph is connected.

```
prob_connected(n: int, p: float) -> float
```

```
prob_connected(3, 0.5)  -> 0.5      # 4 of the 8 graphs
prob_connected(1, 0.3)  -> 1.0      # a single vertex is connected
```

### Constraints
- `connected_graphs`, `labelled_forests`: \(1 \le n \le 80\); `graphs_with_components`: \(0 \le n \le 60\), \(0 \le k \le n\) (the empty
  graph on 0 vertices has 0 components). Exact integers (up to about 950 digits).
- `prob_connected`: \(1 \le n \le 200\), \(0 < p \le 1\); the tests keep the answer above \(10^{-3}\). Relative tolerance \(10^{-9}\).
- Enumerating graphs is hopeless beyond \(n = 7\) (\(2^{21}\) graphs).

### What the interviewer is probing
- Do you see the "component containing vertex 1" decomposition, and why it gives a recursion that inverts
  "all graphs" into "connected graphs" (equivalently, \(C = \log G\) for exponential generating functions)?
- Can you reuse the same decomposition for \(k\) components and for forests (with Cayley's \(m^{m-2}\) trees)?
- For the follow-up: how does the same conditioning work with probabilities, and where can the floating-point
  arithmetic lose accuracy?
