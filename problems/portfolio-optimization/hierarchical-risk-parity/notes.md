### The idea
Markowitz-style weights need \(\Sigma^{-1}\), which amplifies estimation error; inverse-variance weights ignore
correlation entirely. HRP takes a middle road: use the correlations only to decide which assets belong
together (a tree), then allocate top-down between groups by their risk, as if each split were a two-asset
inverse-variance problem. No matrix is ever inverted, and correlated assets compete for one share of capital
instead of each getting their own.

### Derivation
**Clustering.** \(d_{ij} = \sqrt{(1 - \rho_{ij})/2}\) is a proper metric (it is \(\lVert z_i - z_j\rVert/2\) for
standardised return vectors), 0 for \(\rho = 1\) and 1 for \(\rho = -1\). Single linkage merges the closest pair of
clusters, with \(d(k, a \cup b) = \min(d(k, a), d(k, b))\). The merge heights of single linkage are exactly the
edge weights of the minimum spanning tree of the distance graph (Kruskal's algorithm is single linkage).

**Order.** Reading the leaves of the final cluster puts every cluster in a contiguous block, so the reordered
covariance matrix has its large entries near the diagonal (quasi-diagonal).

**Bisection.** For a half with inverse-variance weights \(u_i \propto 1/\Sigma_{ii}\), \(V = u^\top\Sigma u\).
Between two halves, \(\alpha = 1 - V_1/(V_1 + V_2) = V_2/(V_1 + V_2)\): the inverse-variance rule for two
uncorrelated "assets" (the halves). An asset's weight is the product of the factors along its path.

### Sanity checks
- Diagonal \(\Sigma\): \(V\) of a group is \(1/\sum_{i}1/\sigma_i^2\), so each split is proportional to the sums of
  inverse variances and the final weights are exactly inverse variance, whatever the order.
- Two assets: inverse variance, whatever the correlation (the cross term never enters).
- Symmetric assets: equal weights.
- Weights are always positive and add up to one.

### Usual mistakes
- Splitting by the tree's two children instead of halving the ordered list (that is a reasonable variant, but
  not the one specified, and gives different weights when the tree is unbalanced).
- Using the cluster's minimum-variance portfolio or equal weights inside a half instead of inverse variance.
- Giving the first half \(V_1/(V_1 + V_2)\) instead of \(1 - V_1/(V_1 + V_2)\): the riskier half must get less.
- Losing the tie rule: with equal correlations every merge is a tie, and the answer depends on the rule.
- Computing \(1 - \rho\) for a copied asset as a tiny positive number and taking its square root, which turns a
  \(10^{-16}\) rounding error into a distance of \(10^{-8}\).

### Follow-ups an interviewer asks next
- *Why single linkage?* It is the original choice; it chains (long thin clusters). Average or Ward linkage give
  more balanced trees; HRP variants use them and cut the tree instead of halving the order.
- *The original paper computes a second distance, the Euclidean distance between the columns of \(d\). Why?* It
  compares each pair of assets by how they relate to all others, which makes the tree less sensitive to a single
  noisy correlation.
- *Does HRP beat Markowitz out of sample?* It tends to have lower out-of-sample variance than plug-in minimum
  variance when \(\Sigma\) is poorly estimated, and higher than the true minimum variance; it is a regulariser,
  not an optimiser.
- *Complexity?* \(O(n^2)\) distances, \(O(n^2)\) to \(O(n^3)\) clustering, \(O(n^2\log n)\) bisection.
