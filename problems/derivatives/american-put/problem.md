---
title: The American Put and Its Exercise Boundary
difficulty: Medium
order: 9
minutes: 25
tags: american options, binomial tree, backward induction, optimal stopping
refs: Zhou, ch. 6.1 (American v.s. European options)
---
An American put can be exercised at any time. Holding it is an optimal stopping problem: at each moment compare
what you get by exercising now (\(K - S\)) with what the option is worth if you wait. Below some critical stock
price, waiting is worth less: you would rather have the strike in cash now and earn interest on it. That critical
price, as a function of time, is the **early-exercise boundary**.

Use the \(n\)-step CRR tree: \(\Delta t = T/n\), \(u = e^{\sigma\sqrt{\Delta t}}\), \(d = 1/u\),
\(p = (e^{(r-q)\Delta t} - d)/(u - d)\), discount \(e^{-r\Delta t}\) per step. Node \(j\) at step \(i\) has price
\(S_{i,j} = S u^{2j - i}\) for \(j = 0, \dots, i\). Exercise is allowed at steps \(0, \dots, n - 1\) and at expiry.
A node is an **exercise node** when its intrinsic value \(K - S_{i,j}\) is **strictly** greater than its
continuation value.

```
american_put(S, K, T, r, q, sigma, n) -> float or None
exercise_boundary(S, K, T, r, q, sigma, n) -> list or None
```

- `american_put`: the tree price at the root.
- `exercise_boundary`: a list of length \(n\); entry \(i\) is the largest \(S_{i,j}\) that is an exercise node at step
  \(i\), or `None` if step \(i\) has none.

Both return `None` if \(p \notin (0, 1)\).

### Example
```
american_put(50, 50, 5/12, 0.1, 0, 0.4, 5)        -> 4.48845853...
american_put(50, 50, 5/12, 0.1, 0, 0.4, 500)      -> 4.28302127...
exercise_boundary(50, 50, 5/12, 0.1, 0, 0.4, 5)   -> [None, None, None, 35.3611176..., 39.6893503...]
```

### Follow-up: the early-exercise premium
```
early_exercise_premium(S, K, T, r, q, sigma, n) -> float or None    # American minus European, same tree
```

### Constraints
- \(1 \le n \le 1500\); \(1 \le S, K \le 10^4\), \(0.3 \le K/S \le 3\), \(0.01 \le T \le 5\), \(0.005 \le r \le 0.2\),
  \(0 \le q \le 0.1\), \(0.05 \le \sigma \le 1\). Rates are strictly positive in every test.
- Prices are compared with a relative tolerance of \(10^{-9}\) and an absolute tolerance of \(10^{-12}\); boundary
  entries with a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you write the backward induction with the exercise decision, and say why it solves the stopping problem?
- Why is it never optimal to exercise an American call on a non-dividend stock early, but often optimal for a put?
- What does the boundary look like (rising to \(K\) at expiry, lower for long maturities and with dividends), and
  why does it zig-zag on a tree?
