### The idea
The code records, in a canonical order, where each leaf was attached. It is reversible because the code itself tells
you which vertices are leaves at every stage: a vertex of degree \(d\) is written down exactly \(d - 1\) times (once for
each neighbour removed before it, as long as it is not removed itself), so the current leaves are exactly the
vertices that do not appear in the rest of the code. That makes the code a bijection between trees and all
sequences of length \(n - 2\) over \(n\) labels.

### Derivation
**Encoding** removes the smallest leaf and records its neighbour. **Decoding** inverts it: at step \(i\), the removed leaf is
the smallest vertex not yet removed that does not occur in \(\text{code}[i:]\); join it to \(\text{code}[i]\). After \(n - 2\) steps
join the two survivors. Every sequence decodes to a tree whose code is that sequence, so

$$\#\{\text{labelled trees on } n \text{ vertices}\} = n^{n-2} \quad \text{(Cayley)}.$$

**Linear time.** Keep a pointer \(p\) to the smallest unused leaf candidate. After removing leaf \(\ell\) with neighbour \(x\):
if \(x\) just became a leaf and \(x < p\), it is the next leaf immediately (it is smaller than anything the pointer has
not reached); otherwise advance \(p\) to the next leaf. The pointer only moves forward: \(O(n)\).

**Degrees.** Vertex \(i\) appears \(d_i - 1\) times, so trees with degrees \(d\) are arrangements of a multiset:

$$\frac{(n-2)!}{\prod_i (d_i - 1)!}, \qquad d_i \ge 1,\ \sum_i d_i = 2(n-1).$$

### Sanity checks
- \(n = 3\): 3 trees (choose the middle vertex). \(n = 4\): 16 = 12 paths + 4 stars.
- Stars have constant codes; paths have codes with all distinct entries.
- Summing the degree formula over all valid degree sequences gives \(n^{n-2}\) (the multinomial theorem with all
  variables equal to 1).
- The leaves of the tree are exactly the labels missing from the code: the expected number of leaves of a random
  labelled tree is \(n(1 - 1/n)^{n-2} \approx n/e\).

### Usual mistakes
- Stopping at one vertex (the code has \(n - 2\) entries, not \(n - 1\)).
- Scanning for the smallest leaf every step: \(O(n^2)\).
- Forgetting that a vertex becomes a leaf only when its last appearance in the code has been consumed.
- Returning edges unsorted or with \(u > v\).

### Follow-ups an interviewer asks next
- *Spanning trees of the complete bipartite graph \(K_{a,b}\)?* \(a^{b-1}b^{a-1}\).
- *Rooted labelled forests on \(n\) vertices with \(k\) given roots?* \(k\,n^{n-k-1}\).
- *Expected degree of vertex 1 in a uniform random tree?* \(1 + (n-2)/n\), since each code entry is 1 with probability \(1/n\).
