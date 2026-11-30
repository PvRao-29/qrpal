---
title: Quanto Options and the Drift Adjustment
difficulty: Medium
order: 19
minutes: 25
tags: quanto, change of numeraire, black-scholes
---
A US investor wants exposure to a Japanese index without yen risk. A **quanto** pays the index level, a number of
yen, as the same number of dollars. No currency conversion ever happens at market rates, yet the price depends on
the exchange rate's volatility and on its correlation with the index: hedging the position means holding yen
assets whose dollar value moves with the FX rate.

Notation: the foreign stock \(S\) is priced in foreign currency, with vol \(\sigma_S\) and dividend yield \(q\). The
exchange rate \(X\) is the price of **one unit of foreign currency in domestic currency**, with vol \(\sigma_X\). The two
Brownian motions have correlation \(\rho\). Rates \(r_d\) (domestic) and \(r_f\) (foreign) are continuously compounded.

```
quanto_forward(S, T, r_f, q, sigma_s, sigma_x, rho) -> float
quanto_call(S, K, T, r_d, r_f, q, sigma_s, sigma_x, rho) -> float
```

- `quanto_forward`: the domestic risk-neutral expectation of \(S_T\), the fair value of a contract paying \(S_T\)
  **domestic** units at \(T\) (paid at \(T\)).
- `quanto_call`: today's domestic price of a claim paying \((S_T - K)^+\) domestic units at \(T\).

### Example
```
quanto_forward(100, 1, 0.0, 0.0, 0.2, 0.1, 0.0)             -> 100.0
quanto_forward(100, 1, 0.01, 0.02, 0.2, 0.1, 0.5)           -> 98.0198673...
quanto_call(100, 100, 1, 0.0, 0.0, 0.0, 0.2, 0.1, 0.0)       -> 7.96556745...
quanto_call(3000, 3100, 0.5, 0.05, 0.001, 0.02, 0.25, 0.12, -0.4) -> 159.656423...
```

### Follow-up: the composite (converted) call
A different product: a call on the stock's **domestic** value \(S_TX_T\), struck at \(K\) in domestic currency. Here the
investor keeps the currency risk.

```
compo_call(S, X, K, T, r_d, r_f, q, sigma_s, sigma_x, rho) -> float
```

### Constraints
- \(1 \le S, K \le 10^5\), \(0.3 \le K/F \le 3\) (for the relevant forward), \(0.01 \le X \le 10^3\), \(0.01 \le T \le 5\),
  \(|r_d|, |r_f| \le 0.1\), \(0 \le q \le 0.1\), \(0.01 \le \sigma_S, \sigma_X \le 1\), \(-1 < \rho < 1\).
- Answers are compared with a relative tolerance of \(10^{-9}\) and an absolute tolerance of \(10^{-10}\).

### What the interviewer is probing
- Can you derive the quanto drift adjustment \(-\rho\sigma_S\sigma_X\) by a change of measure, and get its sign right?
- Do you see that the quanto call is a Black–Scholes call on an adjusted forward, discounted at the domestic rate?
- Can you contrast it with the composite option, whose vol is \(\sqrt{\sigma_S^2 + \sigma_X^2 + 2\rho\sigma_S\sigma_X}\)?
