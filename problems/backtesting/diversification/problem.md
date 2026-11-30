---
title: Diversification and the Correlation Floor
difficulty: Medium
order: 11
minutes: 25
tags: portfolio variance, correlation, diversification
refs: Max Dama on Automated Trading, §6.2 (Multiple Strategies); Zhou, ch. 6.4 (Portfolio optimization)
---
Two building blocks for combining strategies.

**Portfolio volatility.** There are \(m\) assets. `vols[i]` is the volatility of asset \(i\), `corr` is the full
\(m \times m\) correlation matrix (symmetric, ones on the diagonal) and `weights[i]` is the position in asset \(i\).
Weights can be any real numbers: they need not sum to 1 and a negative weight is a short. Return the volatility
(standard deviation) of the portfolio return \(\sum_i w_i R_i\).

```
portfolio_vol(weights: list, vols: list, corr: list) -> float
```

**Equal-weight variance.** You run \(n\) strategies. Each has return variance `var` and every pair has the same
correlation `rho`. Return the variance of their equal-weight average \(\frac{1}{n}\sum_i R_i\), as a formula in
`var`, `rho` and `n`.

```
equal_weight_variance(var: float, rho: float, n: int) -> float
```

### Example
```
portfolio_vol([0.6, 0.4], [0.1, 0.2], [[1, 0.5], [0.5, 1]]) -> 0.12165525...   # sqrt(0.0148)
equal_weight_variance(1.0, 0.0, 4) -> 0.25
equal_weight_variance(1.0, 0.5, 4) -> 0.625
```
For the first line: \(0.6^2 \cdot 0.1^2 + 0.4^2 \cdot 0.2^2 + 2 \cdot 0.6 \cdot 0.4 \cdot 0.1 \cdot 0.2 \cdot 0.5 = 0.0036 + 0.0064 + 0.0048\).

### Follow-up: how much does adding strategies buy?
**Combined Sharpe.** \(n\) strategies have the same expected return and the same volatility, so the same Sharpe
ratio `sharpe`, and a common pairwise correlation `rho`. Return the Sharpe ratio of their equal-weight average.

```
combined_sharpe(sharpe: float, rho: float, n: int) -> float
```

**Strategies needed.** As \(n \to \infty\) the equal-weight variance falls to a floor. Return the smallest \(n\)
whose equal-weight variance \(V(n)\) is within a fraction `target` of that floor:
\(V(n) \le (1 + \text{target}) \times \text{floor}\). Return `None` when `rho` is 0: the floor is then 0 and no
finite \(n\) gets relatively close to it.

```
strategies_needed(rho: float, target: float) -> int
```

**Two-asset minimum variance.** Two assets have volatilities `s1` and `s2` and correlation `rho`. You are fully
invested, \(w_1 + w_2 = 1\), and may short either one. Return the weight \(w_1\) on the first asset that minimises
the portfolio variance. Return `None` if `s1 == s2` and `rho == 1`: the assets are then the same bet and every
split has the same variance.

```
min_var_weight(s1: float, s2: float, rho: float) -> float
```

```
combined_sharpe(1.0, 0.0, 4)   -> 2.0
strategies_needed(0.5, 0.03)   -> 34       # V(n) / var = 0.5 + 0.5 / n; 0.5 / 34 <= 0.015 < 0.5 / 33
min_var_weight(1.0, 2.0, 0.0)  -> 0.8
min_var_weight(1.0, 1.0, 0.5)  -> 0.5
```

### Constraints
- `portfolio_vol`: \(1 \le m \le 30\), all `vols` \(> 0\), `corr` is a valid correlation matrix.
- `var`, `s1`, `s2` \(> 0\); \(n \ge 1\); `sharpe` can be any real number.
- `equal_weight_variance` and `combined_sharpe`: \(-1/(n-1) < \rho \le 1\) (any \(\rho \le 1\) when \(n = 1\)), which
  keeps the variance positive. `strategies_needed`: \(0 \le \rho \le 1\) and `target` \(> 0\). `min_var_weight`:
  \(-1 \le \rho \le 1\).
- Float answers are checked to a relative tolerance of \(10^{-9}\). `strategies_needed` must match exactly; the
  tests avoid parameters where \(V(n)\) equals \((1 + \text{target}) \times \text{floor}\) exactly, so round-off
  cannot change the answer, and the answer never exceeds \(10^6\).

### What the interviewer is probing
- Can you write portfolio variance as a double sum and collapse it when everything is symmetric?
- Do you see that correlation, not the number of strategies, sets the limit on diversification?
- Can you minimise a two-asset variance by calculus and interpret a weight above 1 or below 0?
