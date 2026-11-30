---
title: Johansen for a Pair
difficulty: Hard
order: 19
minutes: 45
tags: cointegration, johansen, eigenvalues, maximum likelihood
---
Engle-Granger picks one series as the dependent variable, and its answer changes if you swap them. Johansen's
procedure treats both prices alike: it fits a vector error-correction model and asks how many independent
stationary combinations the pair has, through the eigenvalues of a small matrix.

Stack the two prices as \(Y_t = (y_t, x_t)^\top\), \(t = 0, \dots, n-1\). The model, with no lagged differences, is

$$\Delta Y_t = \mu + \Pi\,Y_{t-1} + \varepsilon_t, \qquad t = 1, \dots, n-1,$$

so \(T = n - 1\) rows. Let \(R_{0t} = \Delta Y_t\) and \(R_{1t} = Y_{t-1}\); if `constant` is true, demean each of them
over the \(T\) rows (that concentrates \(\mu\) out), otherwise use them as they are. With
\(S_{ij} = \frac1T\sum_t R_{it}R_{jt}^\top\) (2 by 2), let \(\lambda_1 \ge \lambda_2\) be the eigenvalues of

$$S_{11}^{-1}S_{10}S_{00}^{-1}S_{01}.$$

The trace statistics are \(-T\sum_{i > r}\log(1 - \lambda_i)\): for \(r = 0\) (no cointegration) both eigenvalues enter, for
\(r \le 1\) only \(\lambda_2\).

```
johansen(y: list, x: list, constant: bool) -> list    # [lambda_1, lambda_2, trace(r = 0), trace(r <= 1)]
```

Return `None` if \(T < 3\) or if \(S_{00}\) or \(S_{11}\) is singular (for example, two exactly collinear price series).

### Example
```
johansen([-2, -2, -2, -2, 0], [0, -1, 1, 0, 0], False)
    -> [0.75, 0.25, 6.695905734286686, 1.1507282898071236]      # 4 log(16/3), 4 log(4/3)
```

Here every cross-product between the two series is zero, so the problem splits into two one-dimensional ones:
\(\lambda\) for \(y\) is \((\sum\Delta y\,y_{-1})^2/(\sum\Delta y^2\sum y_{-1}^2) = 16/64\), and for \(x\) it is \(9/12\).

### Follow-up: the hedge ratio Johansen implies
The eigenvector \(v\) belonging to \(\lambda_1\) is the cointegrating combination \(v^\top Y_t\). Normalise it to
\((1, -b)\) and return \(b\), so that \(y - bx\) is the spread. `None` when the model is undefined or \(v\) has no \(y\)
component.

```
johansen_hedge(y: list, x: list, constant: bool) -> float

johansen_hedge([-2, -2, -2, -2, 0], [0, -1, 1, 0, 0], False)   -> None      # v points along x
johansen_hedge([0, -1, 1, 0, 0], [-2, -2, -2, -2, 0], False)   -> 0.0
```

### Constraints
- \(n \le 1000\); prices with at most 3 decimals. Collinear tests are exact (one series is twice the other).
- Checked to a relative tolerance of \(10^{-8}\) (absolute \(10^{-10}\)).

### What the interviewer is probing
- Can you write the VECM, concentrate out the constant, and build the moment matrices with the right lags?
- Do you recognise the eigenvalues as squared canonical correlations between the changes and the lagged levels,
  and know why they are real and in \([0, 1)\)?
- Do you see why Johansen is symmetric in the two series (and Engle-Granger is not), how to read off the hedge
  ratio, and that the statistics need their own critical values (about 15.5 and 3.8 at 5% for two series with an
  unrestricted constant)?
