---
title: What the Bins Remember
difficulty: Medium
order: 5
minutes: 25
tags: fisher information, cramer-rao bound, normal distribution, numerical stability
---
A quantity \(X \sim N(\mu, \sigma^2)\) is not reported exactly. You only learn which **bin** it fell into: the
real line is cut at the points \(c_1 < c_2 < \dots < c_k\) (`cuts`), giving \(k + 1\) bins
\((-\infty, c_1], (c_1, c_2], \dots, (c_k, \infty)\). With no cuts there is one bin.

Return the **Fisher information** about \(\mu\) (with \(\sigma\) known) contained in one such binned observation,

$$I(\mu) = E\Big[\Big(\frac{\partial}{\partial\mu}\log P(\text{bin} \mid \mu)\Big)^2\Big].$$

```
binned_information(cuts: list, mu: float, sigma: float) -> float
```

The exact observation would carry \(1/\sigma^2\).

### Example
```
binned_information([0.0], 0.0, 1.0)      -> 0.6366198    # 2/pi: only the sign of X - mu
binned_information([1.0], 0.0, 1.0)      -> 0.4386289
binned_information([], 0.0, 1.0)         -> 0.0
```

### Follow-up: when sigma is unknown too
**(a)** Return the \(2 \times 2\) Fisher information matrix of one binned observation for the parameters
\((\mu, \sigma)\), in that order: \([[I_{\mu\mu}, I_{\mu\sigma}], [I_{\sigma\mu}, I_{\sigma\sigma}]]\).

**(b)** For \(n\) independent binned observations, return the Cramér-Rao lower bounds on the variance of an
unbiased estimator of \(\mu\): first with \(\sigma\) known, then with \(\sigma\) unknown (estimated jointly). Return
`None` for a bound that does not exist because the relevant information is zero or the matrix is singular; with
fewer than two cuts the matrix is singular.

```
binned_information_matrix(cuts: list, mu: float, sigma: float) -> list   # [[I_mm, I_ms], [I_sm, I_ss]]
binned_crb(cuts: list, mu: float, sigma: float, n: int) -> list           # [sigma known, sigma unknown]
```

```
binned_information_matrix([0.0], 0.0, 1.0) -> [[0.6366198, 0.0], [0.0, 0.0]]
binned_crb([0.0], 0.0, 1.0, 100)           -> [0.0157080, None]          # pi / 200
binned_crb([-1.0, 1.0], 0.0, 1.0, 50)      -> [0.0270975, 0.0270975]
```

### Constraints
- 0 to 12 distinct cuts, given in increasing order, at least 0.01 standard deviations apart; \(\sigma > 0\).
- Cuts can lie up to 35 standard deviations from \(\mu\), and in some tests every cut is far from \(\mu\): the
  answer is then astronomically small (around \(10^{-182}\), say) and must still be right to the tolerance. A bin
  probability of \(10^{-250}\) is an ordinary double; \(1 - \Phi(z)\) computed as a subtraction is not.
- Answers are checked to a relative tolerance of \(10^{-8}\); in the follow-up, entries that are zero only need to be within \(10^{-12}\) of it.

### What the interviewer is probing
- Do you know the definition of Fisher information and how it specialises to a categorical observation?
- Can you get the derivatives of the bin probabilities by the chain rule, and evaluate tail probabilities
  without cancellation?
- Can you say what a nuisance parameter does to the Cramér-Rao bound, and why one cut at the mean keeps
  \(2/\pi\) of the information?
