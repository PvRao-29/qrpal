---
title: Pathwise and Likelihood-Ratio Greeks
difficulty: Medium
order: 21
minutes: 25
tags: monte carlo, greeks, mc greeks
refs: Zhou, ch. 7.3 (Monte Carlo simulation)
---
When a price comes from Monte Carlo, so must its Greeks. Bumping the input and re-simulating is noisy and biased.
Two better ideas: differentiate the payoff along each simulated path (**pathwise**), or differentiate the
probability density of the simulated outcome instead (**likelihood ratio**). Each works where the other fails,
and knowing which to use is a standard quant question.

Price a European call by simulating the terminal price only:
\(S_T = S\exp\big((r - q - \tfrac12\sigma^2)T + \sigma\sqrt T\,Z\big)\), discounted payoff \(e^{-rT}(S_T - K)^+\), one sample per
given normal \(Z\) in `normals` (a list of \(M\) floats). Each Greek is the sample mean of a per-path estimator.

```
mc_delta(S, K, T, r, q, sigma, normals, method) -> float     # method "pathwise" or "lr"
mc_vega(S, K, T, r, q, sigma, normals, method) -> float
```

- **pathwise**: the derivative of the discounted payoff with respect to \(S\) (or \(\sigma\)) along the path, holding \(Z\)
  fixed; at the kink use \(1\{S_T > K\}\).
- **lr** (likelihood ratio): the discounted payoff times the derivative, with respect to \(S\) (or \(\sigma\)), of the log
  of the density of \(S_T\), evaluated at the simulated \(S_T\).

### Example
```
mc_delta(100, 100, 1, 0, 0, 0.2, [0.0, 1.0], "pathwise")   -> 0.5986086...
mc_delta(100, 100, 1, 0, 0, 0.2, [0.0, 1.0], "lr")         -> 0.4930434...
```

### Part 2: which is noisier?
```
mc_stderr(S, K, T, r, q, sigma, normals, greek, method) -> float     # greek "delta" or "vega"
```
the standard error of the estimator: the sample standard deviation of the per-path values (divisor \(M - 1\)) over
\(\sqrt M\).

### Follow-up: a digital
For a cash-or-nothing digital call (pays 1 if \(S_T > K\)) the pathwise derivative is zero on every path. Return the
likelihood-ratio delta of the digital.

```
digital_delta(S, K, T, r, q, sigma, normals) -> float
```

### Constraints
- \(2 \le M \le 20{,}000\); \(1 \le S, K \le 10^4\), \(0.5 \le K/S \le 2\), \(0.05 \le T \le 5\), \(|r|, q \le 0.1\),
  \(0.05 \le \sigma \le 1\).
- Answers are compared with a relative tolerance of \(10^{-9}\) and an absolute tolerance of \(10^{-12}\), except the
  convergence tests (named so), which use 20,000 stratified normals and compare with the exact Black–Scholes Greek
  at a relative tolerance of \(3 \times 10^{-3}\).

### What the interviewer is probing
- Can you derive both estimators, including the score \(\partial_\sigma\log f\) for vega?
- Do you know when pathwise is valid (payoff continuous in the parameter) and when it fails (digitals, barriers)?
- Do you know that LR estimators are noisier, especially for small \(\sigma\sqrt T\), and why?
