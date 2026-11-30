---
title: Delta Hedging Along a Path
difficulty: Medium
order: 12
minutes: 25
tags: delta hedging, gamma-theta, greeks
refs: Zhou, ch. 6.2 (Delta, Gamma, Theta)
---
You sell a call at its Black–Scholes price and delta-hedge it at discrete times. If the stock then moves with
exactly the volatility you sold, you roughly break even; if it moves more, you lose; less, you win. The bookkeeping
behind that sentence is what every options desk runs every day, and the **gamma–theta** identity explains the
answer one step at a time.

You are given one price path \(S_0, S_1, \dots, S_N\) at times \(t_i = iT/N\). At \(t_0\) you sell one European call
(strike \(K\), expiry \(T\)) for its Black–Scholes price at volatility \(\sigma\) (no dividends, continuously
compounded rate \(r\)). At each \(t_i\), \(i = 0, \dots, N - 1\), you rebalance to hold \(\Delta_i\) shares, the
Black–Scholes call delta at \((S_i, T - t_i, \sigma)\). The portfolio is self-financing: the premium and every
rebalancing go through a cash account that grows by \(e^{r T/N}\) per step (negative cash is a loan at the same
rate). At \(T\) you pay the call's payoff \((S_N - K)^+\).

```
hedge_pnl(path: list, K: float, T: float, r: float, sigma: float) -> float
```

Return the final P&L at \(T\): cash plus \(\Delta_{N-1}S_N\) minus the payoff.

### Example
```
hedge_pnl([100, 100], 100, 1, 0.05, 0.2)        -> 7.72129588...      # one step, the stock goes nowhere
hedge_pnl([100] * 11, 100, 1, 0.0, 0.2)         -> 7.96556745...   # never moves: you keep the premium
```

### Part 2: the gamma–theta estimate
Over one step the hedged short call earns about \(\tfrac12\Gamma_iS_i^2(\sigma^2\Delta t - R_i^2)\), where \(R_i = S_{i+1}/S_i - 1\)
and \(\Gamma_i\) is the Black–Scholes gamma at \((S_i, T - t_i, \sigma)\). Return the sum of these terms, each carried to
\(T\) at the cash rate:

$$\sum_{i=0}^{N-1} \tfrac12\Gamma_iS_i^2\big(\sigma^2\Delta t - R_i^2\big)\,e^{r(T - t_{i+1})}, \qquad \Delta t = T/N.$$

```
gamma_theta_estimate(path, K, T, r, sigma) -> float
```

### Follow-up: hedging at a different vol
Sell at \(\sigma_{price}\) but compute every delta at \(\sigma_{hedge}\) (the premium uses \(\sigma_{price}\)).

```
hedge_pnl_two_vols(path, K, T, r, sigma_price, sigma_hedge) -> float
```

### Constraints
- \(1 \le N \le 1000\), prices positive, \(0.5 \le K/S_0 \le 2\), \(0.05 \le T \le 3\), \(|r| \le 0.1\), \(0.05 \le \sigma \le 1\).
- Answers are compared with a relative tolerance of \(10^{-8}\) and an absolute tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you run a self-financing hedge correctly: premium in, rebalancing costs, interest on cash, payoff out?
- Do you know why the hedged P&L is a sum of \(\tfrac12\Gamma S^2(\sigma_{implied}^2 - \sigma_{realised}^2)\,dt\) terms, and so
  depends on *where* the stock was when it moved, not only on realised vol?
- Do you know what changes when you hedge at the realised vol instead of the implied?
