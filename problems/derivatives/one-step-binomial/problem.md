---
title: One Step, Two States
difficulty: Easy
order: 3
minutes: 10
tags: binomial tree, risk-neutral pricing, arbitrage
---
A stock at \(S\) moves in one period of length \(dt\) to either \(uS\) or \(dS\). A bond grows by \(e^{r\,dt}\)
(continuous compounding). An option paying \(V_u\) or \(V_d\) at the end can be copied exactly by \(\Delta\) shares
and some cash, so its price is the cost of the copy. Notice what you never need: the probability of an up move.

```
risk_neutral_prob(u: float, d: float, r: float, dt: float) -> float or None
one_step_price(S: float, K: float, u: float, d: float, r: float, dt: float, kind: str) -> list or None
```

- `risk_neutral_prob` returns the probability \(q\) of the up move under which the stock's expected growth equals
  the bond's. Return `None` if the market admits an arbitrage, which happens unless \(d < e^{r\,dt} < u\).
- `one_step_price` prices a European `"call"` or `"put"` struck at \(K\) and returns `[price, shares, cash]`: the
  replicating portfolio holds `shares` shares and `cash` in the bond today (negative means borrowed), and
  `price = shares * S + cash`. Return `None` under the same arbitrage condition.

### Example
```
risk_neutral_prob(1.2, 0.8, 0, 1)              -> 0.5
one_step_price(100, 100, 1.2, 0.8, 0, 1, "call") -> [10.0, 0.5, -40.0]
one_step_price(20, 21, 1.1, 0.9, 0.12, 0.25, "call") -> [0.632995..., 0.25, -4.367004...]
risk_neutral_prob(1.1, 1.05, 0.2, 1)           -> None    # the bond beats the stock in both states
```

### Follow-up: two steps, European or American
The same \(u\), \(d\) apply in each of two periods of length \(dt\) (so the tree recombines: up-down and down-up both
lead to \(udS\)). Price the option at the root. If `american` is true the holder may also exercise at time 0 or at
the end of the first period, receiving the intrinsic value.

```
two_step_price(S, K, u, d, r, dt, kind, american) -> float or None
```
```
two_step_price(100, 100, 1.2, 0.8, 0, 1, "put", False)  -> 11.0
```

### Constraints
- \(0 < d < u\), \(0 < S, K \le 10^4\), \(-0.1 \le r \le 0.5\), \(0 < dt \le 5\). `kind` is `"call"` or `"put"`.
- Floats are compared with a relative tolerance of \(10^{-9}\) and an absolute tolerance of \(10^{-9}\).
  No test has \(e^{r\,dt}\) within \(10^{-9}\) of \(u\) or \(d\).

### What the interviewer is probing
- Can you set up the replicating portfolio and solve for \(\Delta\) and the cash?
- Do you see that \(q\) comes from no-arbitrage, not from beliefs, and why the real probability drops out?
- Do you know the no-arbitrage condition \(d < e^{r\,dt} < u\), and when early exercise of a put pays?
