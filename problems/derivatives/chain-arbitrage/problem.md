---
title: Is This Option Chain Arbitrage-Free?
difficulty: Easy
order: 4
minutes: 15
tags: arbitrage bounds, arbitrage, static replication
refs: Zhou, ch. 6.1 (Price direction of options) and 6.3 (Option Portfolios)
---
Before you fit a model to a row of quoted call prices, check that no model could fit them: some price patterns
are arbitrages on their own. Each check below is the statement "this portfolio never pays less than zero, so it
cannot cost less than zero".

You get European calls on one stock, all expiring at \(T\), at strictly increasing strikes \(K_0 < \dots < K_{n-1}\),
with prices \(C_0, \dots, C_{n-1}\). The stock trades at \(S\) with continuous dividend yield \(q\); the rate \(r\) is
continuously compounded. Report every violation, as `[kind, i]`:

| kind | index `i` | violated when (by more than \(10^{-9}\)) | the portfolio |
|---|---|---|---|
| `"lower"` | the strike | \(C_i < \max(S e^{-qT} - K_i e^{-rT}, 0)\) | call vs. forward, call vs. nothing |
| `"upper"` | the strike | \(C_i > S e^{-qT}\) | call vs. \(e^{-qT}\) shares |
| `"spread"` | left strike of the pair | \(C_{i+1} > C_i\) | bull spread \(K_i / K_{i+1}\) |
| `"spread-bound"` | left strike of the pair | \(C_i - C_{i+1} > (K_{i+1} - K_i)e^{-rT}\) | bear spread plus bonds |
| `"butterfly"` | middle strike | \(\dfrac{C_i - C_{i-1}}{K_i - K_{i-1}} > \dfrac{C_{i+1} - C_i}{K_{i+1} - K_i}\) | butterfly \(K_{i-1}/K_i/K_{i+1}\) |

"By more than \(10^{-9}\)" means the left side exceeds the right side by more than \(10^{-9}\) in the units written
(for `"butterfly"`, the difference of the two slopes).

```
call_violations(S: float, T: float, r: float, q: float, strikes: list, calls: list) -> list
```

The order of the returned pairs does not matter. Return `[]` for a clean chain.

### Example
With prices 12, 5, 1 the slopes are \((5 - 12)/10 = -0.7\) and \((1 - 5)/10 = -0.4\): they increase, so the chain is
convex and clean. Raise the middle price to 7 and the slopes become \(-0.5\) and \(-0.6\): a butterfly that pays at
least zero would cost \(12 - 2 \times 7 + 1 = -1\).

```
call_violations(100, 1, 0, 0, [90, 100, 110], [12, 5, 1])   -> []
call_violations(100, 1, 0, 0, [90, 100, 110], [12, 7, 1])   -> [["butterfly", 1]]
call_violations(100, 1, 0, 0, [90, 100], [9, 2])            -> [["lower", 0]]          # below S - K = 10
call_violations(100, 1, 0, 0, [100, 120], [3, 4])           -> [["spread", 0]]
```

### Follow-up: puts
The same checks for a chain of European puts: `"lower"` is \(P_i < \max(K_i e^{-rT} - S e^{-qT}, 0)\), `"upper"` is
\(P_i > K_i e^{-rT}\), `"spread"` is \(P_{i+1} < P_i\) (by more than \(10^{-9}\)), `"spread-bound"` is
\(P_{i+1} - P_i > (K_{i+1} - K_i)e^{-rT}\), and `"butterfly"` is the same convexity condition as for calls.

```
put_violations(S: float, T: float, r: float, q: float, strikes: list, puts: list) -> list
```
```
put_violations(100, 1, 0, 0, [90, 100, 110], [1, 2, 13])    -> [["spread-bound", 1]]     # 11 for 10 of strike
put_violations(100, 1, 0, 0, [90, 100, 110], [1, 8, 12])    -> [["butterfly", 1]]
```

### Constraints
- \(1 \le n \le 60\), \(0 < S, K \le 10^4\), \(0 < T \le 10\), \(|r|, |q| \le 0.2\); prices are finite and may be negative.
- Tests contain no constraint violated by an amount within a factor of ten of the \(10^{-9}\) threshold.

### What the interviewer is probing
- Do you know the static no-arbitrage conditions on a call chain: bounds, monotonicity, the slope bound, convexity?
- For each one, can you name the portfolio that turns a violation into money?
- Do you see that convexity only needs checking on adjacent triples, and why non-uniform strikes need divided
  differences, not \(C_{i-1} - 2C_i + C_{i+1}\)?
