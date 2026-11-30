---
title: Selling Against the Clock
difficulty: Hard
order: 13
minutes: 45
tags: execution, market impact, optimisation, difference equation
refs: Max Dama on Automated Trading, §7.2 (Slicing Up Orders) and §7.4 (Execution Shortfall); Almgren & Chriss (2000), Optimal execution of portfolio transactions, Journal of Risk 3
---
You hold \(X\) shares and must sell all of them over the next \(N\) periods. Sell quickly and you pay for
pushing the price; sell slowly and you sit on shares whose price can move against you. Find the schedule that
balances the two.

Let \(x_k\) be the number of shares you still hold **after** the trade of period \(k\), so \(x_0 = X\) and
\(x_N = 0\), and let \(n_k = x_{k-1} - x_k\) be the number sold in period \(k\).

- **Impact.** Selling \(n\) shares within one period lowers the price you receive in that period by
  \(\eta\,n\) per share. The effect is temporary: it is gone by the next period. So period \(k\) costs
  \(\eta\,n_k^2\).
- **Risk.** Between the trade of period \(k\) and the trade of period \(k+1\) the price moves by a random
  amount with mean 0 and standard deviation \(\sigma\) per share, independently from period to period. The
  \(x_k\) shares you still hold are exposed to that move, so it adds \(\sigma^2 x_k^2\) to the variance of your
  proceeds.

You choose the schedule to minimise expected cost plus \(\lambda\) times variance, where the arguments
`eta`, `sigma` and `lam` are \(\eta\), \(\sigma\) and the risk aversion \(\lambda\):

$$J(x_1, \dots, x_{N-1}) = \sum_{k=1}^{N}\Big[\,\eta\,(x_{k-1} - x_k)^2 + \lambda\,\sigma^2\,x_k^2\,\Big],
\qquad x_0 = X,\quad x_N = 0.$$

```
optimal_schedule(X: float, N: int, eta: float, sigma: float, lam: float) -> list     # [x_0, x_1, ..., x_N]
```

Return the holdings that minimise \(J\): a list of \(N + 1\) numbers starting with \(X\) and ending with 0.
Shares are divisible, and the \(x_k\) are not otherwise constrained.

### Example
```
optimal_schedule(100, 4, 0.1, 2.0, 0)      -> [100.0, 75.0, 50.0, 25.0, 0.0]    # no risk aversion: equal slices
optimal_schedule(1000, 2, 0.1, 1.0, 0.05)  -> [1000.0, 400.0, 0.0]              # sell 600, then 400
optimal_schedule(2100, 3, 0.1, 1.0, 0.05)  -> [2100.0, 1000.0, 400.0, 0.0]
```

The two-period case can be checked by hand: \(J = 0.1\,[(1000 - x_1)^2 + x_1^2] + 0.05\,x_1^2\) is smallest at
\(x_1 = 400\).

### Follow-up: what did the urgency cost?
```
schedule_cost(X: float, N: int, eta: float, sigma: float, lam: float) -> list     # [impact, variance]
twap_cost(X: float, N: int, eta: float, sigma: float) -> list                     # [impact, variance]
```

Both return the two pieces of the objective separately, **without** the factor `lam`:
\(\text{impact} = \eta \sum_{k=1}^{N} n_k^2\) and \(\text{variance} = \sigma^2 \sum_{k=1}^{N} x_k^2\).
`schedule_cost` evaluates them on the optimal schedule; `twap_cost` on the equal-slice schedule
\(x_k = X\,(1 - k/N)\).

```
schedule_cost(1000, 2, 0.1, 1.0, 0.05)  -> [52000.0, 160000.0]     # objective 52000 + 0.05 * 160000 = 60000
twap_cost(1000, 2, 0.1, 1.0)            -> [50000.0, 250000.0]     # objective 62500: cheaper impact, more risk
```

### Constraints
- \(0 < X \le 10^7\), \(1 \le N \le 2000\), \(\eta > 0\), \(\sigma \ge 0\), \(\lambda \ge 0\).
- Every number is checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) for holdings that are
  essentially zero). This is the exact optimum of the **discrete** problem as stated. The well-known
  continuous-time formula is only an approximation to it and fails the tests with few periods.
- Some tests are long or very urgent schedules (\(N\) in the thousands with \(\lambda\sigma^2/\eta\) near 1,
  or a few dozen periods with \(\lambda\sigma^2/\eta\) in the hundreds of thousands). Whatever method you use
  must not overflow or lose its precision there.

### What the interviewer is probing
- Can you turn "minimise a quadratic in \(N - 1\) unknowns" into one equation linking three neighbouring
  holdings, and recognise what kind of equation that is?
- Do you solve the discrete problem you were given rather than quote the continuous-time answer, and can you
  say when the two agree?
- Do you know the shape (front-loaded, flatter as risk aversion falls, equal slices at zero), what sets its
  time scale, and how your formula behaves numerically when the schedule is long?
