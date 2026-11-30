---
title: Hierarchical Risk Parity
difficulty: Medium
order: 11
minutes: 30
tags: hierarchical risk parity, clustering, risk parity
---
Hierarchical risk parity (HRP) builds a long-only portfolio without inverting the covariance matrix: cluster the
assets by correlation, order them so that similar assets sit together, then split the capital top-down between
halves of that order in inverse proportion to their risk. Implement it with **exactly** these conventions.

**1. Distance.** \(\rho_{ij} = \Sigma_{ij}/\sqrt{\Sigma_{ii}\Sigma_{jj}}\) and \(d_{ij} = \sqrt{(1 - \rho_{ij})/2}\).

**2. Single-linkage clustering.** Start with \(n\) singleton clusters. A cluster's **label** is its smallest asset
index. The distance between two clusters is the smallest \(d_{ij}\) with \(i\) in one and \(j\) in the other.
Repeat until one cluster is left: merge the two clusters at the smallest distance; on a tie, merge the pair
whose labels \((\ell_a, \ell_b)\), \(\ell_a < \ell_b\), are lexicographically smallest. The merged cluster lists
the assets of cluster \(\ell_a\) first (in their order), then those of \(\ell_b\). Record each merge as
`[l_a, l_b, distance]`. Compare distances exactly as computed; ties in the tests are exact.

**3. Order.** The list of the final cluster is the **quasi-diagonal order**.

```
hierarchical_merges(cov: list) -> list     # [[l_a, l_b, distance], ...], n - 1 merges in order
hrp_order(cov: list) -> list               # the asset indices in quasi-diagonal order
```

### Example
```
cov = [[0.04, 0.006, 0.018, 0.0], [0.006, 0.09, 0.0, 0.06], [0.018, 0.0, 0.01, 0.0], [0.0, 0.06, 0.0, 0.0625]]
hierarchical_merges(cov)   -> [[0, 2, 0.223607], [1, 3, 0.316228], [0, 1, 0.670820]]
hrp_order(cov)             -> [0, 2, 1, 3]
```
The correlations are \(\rho_{02} = 0.9\), \(\rho_{13} = 0.8\), \(\rho_{01} = 0.1\), and zero otherwise.

### Part 2: recursive bisection
Start with weight 1 on the whole ordered list. A list of length \(m \ge 2\) is split into its first
\(\lfloor m/2\rfloor\) entries and the remaining ones (by position in the order, not by the tree). For each half
compute the variance \(V\) of its **inverse-variance portfolio** (weights \(\propto 1/\Sigma_{ii}\) within the
half, summing to 1). The first half gets the fraction \(1 - V_1/(V_1 + V_2)\) of the parent's weight and the
second half the rest. Recurse into each half. Return the weights in the original asset order.

```
hrp_weights(cov: list) -> list
```
```
hrp_weights(cov)           -> [0.165457, 0.070784, 0.661830, 0.101929]
```
Here \(V_1 = 0.01376\) for \(\{0, 2\}\) and \(V_2 = 0.065910\) for \(\{1, 3\}\), so \(\{0, 2\}\) gets 82.7%.

### Constraints
- \(1 \le n \le 20\); `cov` is symmetric positive semidefinite with a positive diagonal (it may be singular, e.g. a
  copied asset, which is at distance 0 from its copy; the test with a copy uses volatilities that are exact in
  binary, so \(\rho = 1\) exactly). With \(n = 1\) there are no merges, the order is `[0]`
  and the weight is 1.
- Distances and weights are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)); labels and
  orders exactly.

### What the interviewer is probing
- Can you implement agglomerative clustering with a precise tie rule and a cluster-distance update?
- Do you understand why the order matters for the bisection, and what HRP buys over inverse variance (it
  respects correlation blocks) and over Markowitz (no matrix inversion, so no amplified estimation error)?
- Can you say where HRP is arbitrary (halving the order instead of cutting the tree, the choice of linkage) and
  what the weights reduce to when the covariance is diagonal?
