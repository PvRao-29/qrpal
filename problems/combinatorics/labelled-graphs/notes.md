### The idea
A labelled graph is a set of connected components on disjoint sets of labels. Structures that are "sets of
connected pieces" obey the exponential formula: if \(C(x) = \sum c_n x^n/n!\) counts the connected pieces, then
\(\exp(C(x))\) counts the whole structures. All graphs are easy (\(2^{\binom n2}\)), so the connected ones come from a
logarithm, or, without power series, from conditioning on the component that contains vertex 1.

### Derivation
**Vertex 1.** If the component of vertex 1 has \(m\) vertices, choose the other \(m - 1\) (\(\binom{n-1}{m-1}\) ways), make them
connected (\(c_m\)), and put any graph on the remaining \(n - m\) vertices (\(g_{n-m}\)):

$$g_n = \sum_{m=1}^n\binom{n-1}{m-1}c_m\,g_{n-m} \quad\Longrightarrow\quad c_n = 2^{\binom n2} - \sum_{m=1}^{n-1}\binom{n-1}{m-1}c_m\,2^{\binom{n-m}{2}}.$$

**\(k\) components.** Replace "any graph on the rest" by "a graph with \(k - 1\) components on the rest":
\(a_k(n) = \sum_m \binom{n-1}{m-1}c_m\,a_{k-1}(n-m)\). Equivalently \(n![x^n]\,C(x)^k/k!\).

**Forests.** Components are trees, \(t_m = m^{m-2}\) by Cayley, so \(f_n = \sum_m\binom{n-1}{m-1}m^{m-2}f_{n-m}\), i.e. \(F = e^{T}\).

**Random graphs.** In \(G(n, p)\), vertex 1's component is a specific set \(S\) of size \(m\) iff \(S\) is internally connected and
no edge leaves it: \(P_m (1-p)^{m(n-m)}\), independent pieces. Summing over \(S\):

$$P_n = 1 - \sum_{m=1}^{n-1}\binom{n-1}{m-1}P_m(1-p)^{m(n-m)}.$$

### Sanity checks
- Connected: 1, 1, 4, 38, 728, 26704. Almost every graph is connected for large \(n\): \(c_n/g_n \to 1\) quickly (the
  main failure is an isolated vertex, probability about \(n 2^{-(n-1)}\)).
- Forests: 1, 1, 2, 7, 38, 291, 2932. The counts by components sum to \(2^{\binom n2}\).
- \(G(n, p)\) near \(p = \ln n / n\): the probability of being connected is close to \(e^{-e^{-c}}\) when
  \(p = (\ln n + c)/n\), the probability of no isolated vertex.

### Usual mistakes
- Dividing by the number of components or summing over ordered lists of components (that is \(1/(1 - C)\), not \(e^C\)).
  Fixing the component of vertex 1 is what makes the decomposition unique.
- Forgetting the \(\binom{n-1}{m-1}\) (vertex 1 is in the component, so only \(m - 1\) labels are chosen).
- Computing \(1 - \sum\) in floating point when the answer is tiny: the subtraction cancels. Keep the probabilities
  away from 0, or use the complement only when it is the larger quantity.

### Follow-ups an interviewer asks next
- *Expected number of components of \(G(n, 1/2)\)?* \(1 + \) a tiny correction: \(\sum_k k\,a_k(n)/2^{\binom n2}\).
- *Connected graphs with \(n\) vertices and \(n - 1\) edges?* Trees: \(n^{n-2}\). With \(n\) edges: unicyclic graphs.
- *Why exponential generating functions for labelled objects?* Merging two labelled structures of sizes \(a\) and \(b\) has
  \(\binom{a+b}{a}\) relabellings, exactly the product rule of EGFs.
